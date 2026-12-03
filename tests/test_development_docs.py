"""Negative checks and a standalone-copy probe; no game or SDK is imported."""

import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "development_checker", PROJECT / "tools/check_development.py"
)
checker = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = checker
SPEC.loader.exec_module(checker)


class DevelopmentChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="maa-development-docs-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "product"
        self.root.mkdir()
        entry = "[开发者指南](docs/zh_cn/developers/README.md)\n"
        self.write("README.md", entry)
        self.write("AGENTS.md", entry)
        self.write("docs/zh_cn/developers/README.md", "# 指南\n")
        self.write("todo/README.md", "# Tasks\n")
        self.write(
            "todo/work.md", self.row("D-01", complete=True) + self.row("D-02", "D-01")
        )

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    @staticmethod
    def row(task, dependencies="—", complete=False):
        return f"| [{'x' if complete else ' '}] | {task} | 明确工作及完成证据 | {dependencies} |\n"

    def errors(self):
        return "\n".join(checker.check_project(self.root).errors)

    def test_self_contained_documents_pass(self):
        report = checker.check_project(self.root)
        self.assertEqual(report.errors, [])
        self.assertEqual(report.tasks, 2)

    def test_missing_dependency_fails(self):
        self.write("todo/work.md", self.row("D-01", "H-99"))
        self.assertIn("unknown dependency H-99", self.errors())

    def test_dependency_cycle_fails(self):
        self.write("todo/work.md", self.row("D-01", "D-02") + self.row("D-02", "D-01"))
        self.assertIn("dependency cycle", self.errors())

    def test_complete_task_cannot_depend_on_open_task(self):
        self.write(
            "todo/work.md", self.row("D-01") + self.row("D-02", "D-01", complete=True)
        )
        self.assertIn("completed task depends on open task", self.errors())

    def test_duplicate_task_fails(self):
        self.write("todo/duplicate.md", self.row("D-01"))
        self.assertIn("duplicate TODO D-01", self.errors())

    def test_broken_link_fails(self):
        self.write("docs/zh_cn/developers/README.md", "[missing](missing.md)\n")
        self.assertIn("missing link target", self.errors())

    def test_existing_parent_document_is_not_a_project_dependency(self):
        (self.root.parent / "shared.md").write_text("outside\n", encoding="utf-8")
        self.write("docs/zh_cn/developers/README.md", "[host](../../../../shared.md)\n")
        self.assertIn("link escapes project", self.errors())

    def test_handbook_must_be_an_entrypoint(self):
        self.write("AGENTS.md", "# No entry\n")
        self.assertIn("missing developer handbook entry", self.errors())

    def test_private_host_import_fails(self):
        self.write("src/example.py", "from game_control import game_lease\n")
        self.assertIn("private host import", self.errors())

    def test_sys_path_injection_fails(self):
        self.write("src/example.py", "import sys\nsys.path.insert(0, 'host')\n")
        self.assertIn("sys.path mutation", self.errors())

    def test_python_syntax_error_is_reported(self):
        self.write("src/example.py", "def broken(\n")
        self.assertIn("invalid Python syntax", self.errors())

    def test_real_project_checker_runs_outside_workspace_and_git(self):
        destination = Path(self.temporary.name) / "independent-product"
        shutil.copytree(
            PROJECT,
            destination,
            ignore=shutil.ignore_patterns(
                *checker.EXCLUDED, "*.onnx", "*.reg", ".env*"
            ),
        )
        self.assertFalse((destination / ".git").exists())
        self.assertFalse((destination.parent / ".agents").exists())
        environment = dict(os.environ)
        environment.pop("PYTHONPATH", None)
        result = subprocess.run(
            [sys.executable, "-I", str(destination / "tools/check_development.py")],
            cwd=self.temporary.name,
            env=environment,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Static checks only", result.stdout)


if __name__ == "__main__":
    unittest.main()
