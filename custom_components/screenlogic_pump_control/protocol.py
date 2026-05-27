"""Data models for pump status."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PumpPreset:
    preset_index: int
    circuit_id: int
    circuit_name: str
    speed: int
    is_rpms: bool


@dataclass
class PumpStatus:
    pump_index: int
    pump_type: int
    is_running: bool
    watts: int
    rpms: int
    gpms: int
    presets: list[PumpPreset] = field(default_factory=list)
