"""Read-only checks for project documents, TODOs and common portability mistakes."""

import argparse
import ast
from dataclasses import dataclass, field
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


HANDBOOK = "docs/zh_cn/developers/README.md"
EXCLUDED = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    "artifacts",
    ".local",
    "debug",
}
TASK_ROW = re.compile(r"^\| \[([ x])\] \| ([A-Z]-\d{2,}) \| (.*?) \| (.*?) \|$")
TASK_REF = re.compile(r"\b[A-Z]-\d{2,}\b")
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
PRIVATE_IMPORTS = {"game_control", "game_desktop", "game_desktop_bridge", "legacy"}


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    documents: int = 0
    tasks: int = 0
    sources: int = 0


def project_files(root, report):
    files = []
    for parent, directories, names in os.walk(root, followlinks=False):
        directories[:] = sorted(d for d in directories if d not in EXCLUDED)
        for name in directories + sorted(names):
            path = Path(parent) / name
            if path.is_symlink():
                report.errors.append(
                    f"{path.relative_to(root)}: symlink needs a portable resource strategy"
                )
            elif path.is_file():
                files.append(path)
    return files


def check_links(root, documents, report):
    for path, text in documents.items():
        for match in LINK.finditer(text):
            target = match.group(1).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            parts = urlsplit(target)
            if parts.scheme in {"http", "https", "mailto"}:
                continue
            location = (
                f"{path.relative_to(root)}:{text.count(chr(10), 0, match.start()) + 1}"
            )
            if parts.scheme or parts.netloc:
                report.errors.append(f"{location}: unsupported portable link {target}")
                continue
            if not parts.path:
                continue
            relative = Path(unquote(parts.path))
            resolved = (path.parent / relative).resolve()
            if relative.is_absolute() or not resolved.is_relative_to(root):
                report.errors.append(f"{location}: link escapes project: {target}")
            elif not resolved.exists():
                report.errors.append(f"{location}: missing link target: {target}")


def check_tasks(root, documents, report):
    tasks = {}
    for path, text in documents.items():
        if path.parent != root / "todo":
            continue
        for number, line in enumerate(text.splitlines(), 1):
            row = TASK_ROW.match(line)
            if row is None:
                if line.startswith(("| [ ] |", "| [x] |")):
                    report.errors.append(
                        f"{path.relative_to(root)}:{number}: malformed TODO row"
                    )
                continue
            status, task, description, dependencies = row.groups()
            if task in tasks:
                report.errors.append(
                    f"{path.relative_to(root)}:{number}: duplicate TODO {task}"
                )
                continue
            if not description.strip():
                report.errors.append(f"{task}: missing work/completion description")
            tasks[task] = (status == "x", TASK_REF.findall(dependencies))
    report.tasks = len(tasks)
    if not tasks:
        report.errors.append("todo: no identified tasks")
    for task, (complete, dependencies) in tasks.items():
        for dependency in dependencies:
            if dependency not in tasks:
                report.errors.append(f"{task}: unknown dependency {dependency}")
            elif complete and not tasks[dependency][0]:
                report.errors.append(
                    f"{task}: completed task depends on open task {dependency}"
                )
    visiting = set()
    visited = set()

    def visit(task):
        if task in visiting:
            report.errors.append(f"TODO dependency cycle at {task}")
            return
        if task in visited or task not in tasks:
            return
        visiting.add(task)
        for dependency in tasks[task][1]:
            visit(dependency)
        visiting.remove(task)
        visited.add(task)

    for task in tasks:
        visit(task)


def check_source(root, path, text, report):
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError as error:
        report.errors.append(
            f"{path.relative_to(root)}:{error.lineno}: invalid Python syntax"
        )
        return
    for node in ast.walk(tree):
        modules = []
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level:
            modules = [node.module or ""]
        for module in modules:
            if module.split(".", 1)[0] in PRIVATE_IMPORTS:
                report.errors.append(
                    f"{path.relative_to(root)}:{node.lineno}: private host import {module}"
                )
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        owner = node.func.value
        if (
            node.func.attr in {"append", "insert", "extend", "clear", "remove", "pop"}
            and isinstance(owner, ast.Attribute)
            and owner.attr == "path"
            and isinstance(owner.value, ast.Name)
            and owner.value.id == "sys"
        ):
            report.errors.append(
                f"{path.relative_to(root)}:{node.lineno}: sys.path mutation is not portable"
            )


def check_project(project):
    root = Path(project).resolve()
    report = Report()
    if not root.is_dir():
        report.errors.append("project root does not exist")
        return report
    for relative in ("README.md", "AGENTS.md", "todo/README.md", HANDBOOK):
        if not (root / relative).is_file():
            report.errors.append(f"missing required document: {relative}")
    documents = {}
    for path in project_files(root, report):
        is_source = path.suffix == ".py" and path.relative_to(root).parts[0] in {
            "src",
            "tools",
            "tests",
        }
        if path.suffix != ".md" and not is_source:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            report.errors.append(
                f"{path.relative_to(root)}: cannot read UTF-8 text: {error}"
            )
            continue
        if path.suffix == ".md":
            documents[path] = text
        if is_source:
            report.sources += 1
            check_source(root, path, text, report)
    report.documents = len(documents)
    for relative in ("README.md", "AGENTS.md"):
        if HANDBOOK not in documents.get(root / relative, ""):
            report.errors.append(f"{relative}: missing developer handbook entry")
    check_links(root, documents, report)
    check_tasks(root, documents, report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    args = parser.parse_args(argv)
    report = check_project(args.root)
    if report.errors:
        for error in report.errors:
            print(f"FAIL {error}", file=sys.stderr)
        return 1
    print(
        f"PASS development checks: {report.documents} documents, {report.tasks} tasks, {report.sources} Python sources"
    )
    print("Static checks only; not SDK, image recognition or game validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
