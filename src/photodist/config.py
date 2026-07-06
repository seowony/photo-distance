"""Configuration layer.

All run parameters (fields, bands, match radii, prior settings) live in configs/*.yaml.
Heavy data lives outside the repo under $PHOTODIST_DATA_DIR (see .env.example).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()  # picks up .env at the repo root if present


@dataclass(frozen=True)
class FieldDef:
    """A circular sky field in Galactic coordinates (degrees)."""

    name: str
    l: float
    b: float
    radius: float
    ebv_sfd_approx: float | None = None

    def __post_init__(self) -> None:
        if not (0.0 <= self.l < 360.0):
            raise ValueError(f"{self.name}: l={self.l} out of [0, 360)")
        if not (-90.0 <= self.b <= 90.0):
            raise ValueError(f"{self.name}: b={self.b} out of [-90, 90]")
        if self.radius <= 0:
            raise ValueError(f"{self.name}: radius must be positive")


def data_dir() -> Path:
    """Root directory for all heavy data. Raises with guidance if unset."""
    root = os.environ.get("PHOTODIST_DATA_DIR", "").strip()
    if not root:
        raise RuntimeError(
            "PHOTODIST_DATA_DIR is not set. Copy .env.example to .env and edit it."
        )
    path = Path(root).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_fields(path: str | Path = "configs/pilot_fields.yaml") -> list[FieldDef]:
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    if not isinstance(raw, dict) or "fields" not in raw:
        raise ValueError(f"{path}: expected a top-level 'fields' list")
    return [FieldDef(**entry) for entry in raw["fields"]]


def load_bands(path: str | Path = "configs/bands.yaml") -> dict:
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    if "catalogs" not in raw:
        raise ValueError(f"{path}: expected a top-level 'catalogs' mapping")
    return raw["catalogs"]
