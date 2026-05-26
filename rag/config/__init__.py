import os
from pathlib import Path

import yaml

_CONFIG = None
_BASE_DIR = Path(__file__).resolve().parents[2]


def get_config():
    global _CONFIG
    if _CONFIG is None:
        config_path = Path(__file__).parent / "generation.yaml"
        with open(config_path, encoding="utf-8") as f:
            _CONFIG = yaml.safe_load(f)
    return _CONFIG


def project_path(relative: str) -> str:
    return str(_BASE_DIR / relative)
