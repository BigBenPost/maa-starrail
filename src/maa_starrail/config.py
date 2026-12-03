"""Strict local configuration; no account or machine defaults."""

from dataclasses import dataclass
import json
from pathlib import Path
import re


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate configuration key: {key}")
        result[key] = value
    return result


@dataclass(frozen=True)
class Config:
    uid: str
    hwnd: int
    executable: Path
    models: Path
    artifacts: Path
    isolated_desktop: bool
    budget_seconds: int
    mode: str = "standalone"

    @classmethod
    def load(cls, path: Path):
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if not isinstance(data, dict) or set(data) != set(cls.__dataclass_fields__):
            raise ValueError("configuration must contain exactly: " + ", ".join(cls.__dataclass_fields__))
        if not isinstance(data["uid"], str) or not re.fullmatch(r"[0-9]{9}", data["uid"]):
            raise ValueError("uid must be an explicit nine-digit string")
        if type(data["hwnd"]) is not int or data["hwnd"] <= 0:
            raise ValueError("hwnd must be a positive integer")
        if data["mode"] != "standalone":
            raise ValueError("Workspace integration is not implemented; selected mode is blocked")
        if type(data["isolated_desktop"]) is not bool:
            raise ValueError("isolated_desktop must be a boolean")
        if type(data["budget_seconds"]) is not int or not 1 <= data["budget_seconds"] <= 180:
            raise ValueError("budget_seconds must be an integer in [1, 180]")
        for key in ("executable", "models", "artifacts"):
            if not isinstance(data[key], str) or not data[key]:
                raise ValueError(f"{key} must be an explicit path")
            candidate = Path(data[key]).expanduser()
            data[key] = (path.resolve().parent / candidate).resolve()
        return cls(**data)
