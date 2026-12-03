"""Explicit, immutable model acquisition; no network operation on import or startup."""

import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

ASSETS = Path(__file__).parent / "assets"


def model_manifest():
    return json.loads((ASSETS / "models.json").read_text(encoding="utf-8"))


def resource_digest():
    digest = hashlib.sha256()
    for path in sorted(p for p in ASSETS.rglob("*") if p.is_file()):
        digest.update(path.relative_to(ASSETS).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
    return digest.hexdigest()


def check_models(bundle: Path):
    for name, entry in model_manifest().items():
        path = bundle / "model" / "ocr" / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"missing or mismatched OCR model: {name}; run models explicitly")


def fetch_models(bundle: Path):
    for name, entry in model_manifest().items():
        path = bundle / "model" / "ocr" / name
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]:
            continue
        with urlopen(entry["url"], timeout=60) as response:
            data = response.read(entry["bytes"] + 1)
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError(f"download integrity failure: {name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".part")
        try:
            temporary.write_bytes(data)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
