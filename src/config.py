"""Typed settings loaded from config/settings.yaml via pydantic."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel

DEFAULT_SETTINGS_PATH = Path("config/settings.yaml")


class GenuineConfig(BaseModel):
    n: int
    n_factors: int
    decades: int


class FabricationConfig(BaseModel):
    n_genuine: int
    n_fabricated: int
    pattern: str
    threshold: float


class ApplicabilityConfig(BaseModel):
    min_orders_of_magnitude: float
    min_distinct_leading_digits: int
    min_order_spread: float


class DiagnosticsConfig(BaseModel):
    alpha: float


class ArenaConfig(BaseModel):
    n_trials: int
    block_size: int
    fabricated_fraction: float


class Settings(BaseModel):
    seed: int
    genuine: GenuineConfig
    fabrication: FabricationConfig
    applicability: ApplicabilityConfig
    diagnostics: DiagnosticsConfig
    arena: ArenaConfig


def load_settings(path: Path | None = None) -> Settings:
    """Read and validate config/settings.yaml (or an explicit path)."""
    source = path if path is not None else DEFAULT_SETTINGS_PATH
    raw = yaml.safe_load(source.read_text(encoding="utf-8"))
    return Settings(**raw)
