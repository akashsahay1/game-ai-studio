"""
Level specification schema for Level Forge.

This is the contract between THE CREATOR (the authoring app you tweak levels in)
and THE UNREAL BRIDGE (the script that assembles the real level in UE5).

A level is plain data: a theme, some placed objects, lights, a player start, and
atmosphere settings. The Creator produces it; the bridge consumes it. Keeping it
as dependency-free dataclasses means both sides — and any future tool — can read
and write levels without pulling in Unreal or a UI framework.

Coordinates use Unreal's convention: X forward, Y right, Z up, in centimeters.
Rotations are (pitch, yaw, roll) in degrees.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


SCHEMA_VERSION = 1


# --------------------------------------------------------------------------- #
# Primitives
# --------------------------------------------------------------------------- #
@dataclass
class Vec3:
    """A 3D vector. Position in cm, or scale as a multiplier (default 1,1,1)."""

    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def as_list(self) -> list[float]:
        return [self.x, self.y, self.z]

    @classmethod
    def from_any(cls, data: Any) -> "Vec3":
        if data is None:
            return cls()
        if isinstance(data, dict):
            return cls(float(data.get("x", 0)), float(data.get("y", 0)), float(data.get("z", 0)))
        if isinstance(data, (list, tuple)):
            vals = list(data) + [0, 0, 0]
            return cls(float(vals[0]), float(vals[1]), float(vals[2]))
        raise TypeError(f"Cannot read Vec3 from {type(data).__name__}: {data!r}")


@dataclass
class Rotator:
    """Rotation in degrees, Unreal order: pitch (Y), yaw (Z), roll (X)."""

    pitch: float = 0.0
    yaw: float = 0.0
    roll: float = 0.0

    @classmethod
    def from_any(cls, data: Any) -> "Rotator":
        if data is None:
            return cls()
        if isinstance(data, dict):
            return cls(
                float(data.get("pitch", 0)),
                float(data.get("yaw", 0)),
                float(data.get("roll", 0)),
            )
        if isinstance(data, (list, tuple)):
            vals = list(data) + [0, 0, 0]
            return cls(float(vals[0]), float(vals[1]), float(vals[2]))
        raise TypeError(f"Cannot read Rotator from {type(data).__name__}: {data!r}")


# --------------------------------------------------------------------------- #
# Placeable entities
# --------------------------------------------------------------------------- #
@dataclass
class Placement:
    """
    One thing placed in the world.

    `asset` is a FRIENDLY KEY ("floor", "pillar", "torch"), not a UE path. The
    bridge resolves it through the asset map, so the Creator never needs to know
    where anything lives in Unreal's content tree. Unresolved keys fall back to a
    grey primitive, so a level always builds even before real assets are imported.
    """

    asset: str
    location: Vec3 = field(default_factory=Vec3)
    rotation: Rotator = field(default_factory=Rotator)
    scale: Vec3 = field(default_factory=lambda: Vec3(1, 1, 1))
    name: str = ""  # optional label; the bridge auto-names if blank

    def to_dict(self) -> dict[str, Any]:
        return {
            "asset": self.asset,
            "location": self.location.as_list(),
            "rotation": [self.rotation.pitch, self.rotation.yaw, self.rotation.roll],
            "scale": self.scale.as_list(),
            "name": self.name,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Placement":
        if "asset" not in d:
            raise ValueError(f"placement missing required 'asset' key: {d!r}")
        return cls(
            asset=str(d["asset"]),
            location=Vec3.from_any(d.get("location")),
            rotation=Rotator.from_any(d.get("rotation")),
            scale=Vec3.from_any(d.get("scale")) if d.get("scale") is not None else Vec3(1, 1, 1),
            name=str(d.get("name", "")),
        )


@dataclass
class Light:
    """A light. type is one of: point, spot, directional."""

    type: str = "point"
    location: Vec3 = field(default_factory=Vec3)
    rotation: Rotator = field(default_factory=Rotator)
    intensity: float = 5000.0  # candelas (point/spot); lux-ish for directional
    color: Vec3 = field(default_factory=lambda: Vec3(1, 1, 1))  # linear RGB 0..1
    radius: float = 1500.0  # attenuation radius in cm (point/spot); how far the light reaches
    name: str = ""

    VALID_TYPES = ("point", "spot", "directional")

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "location": self.location.as_list(),
            "rotation": [self.rotation.pitch, self.rotation.yaw, self.rotation.roll],
            "intensity": self.intensity,
            "color": self.color.as_list(),
            "radius": self.radius,
            "name": self.name,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Light":
        return cls(
            type=str(d.get("type", "point")),
            location=Vec3.from_any(d.get("location")),
            rotation=Rotator.from_any(d.get("rotation")),
            intensity=float(d.get("intensity", 5000.0)),
            color=Vec3.from_any(d.get("color")) if d.get("color") is not None else Vec3(1, 1, 1),
            radius=float(d.get("radius", 1500.0)),
            name=str(d.get("name", "")),
        )


@dataclass
class Atmosphere:
    """Mood settings the bridge maps onto fog, sky, and post-process."""

    fog_density: float = 0.02  # 0 = clear, ~0.1 = thick
    fog_color: Vec3 = field(default_factory=lambda: Vec3(0.5, 0.5, 0.6))
    time_of_day: float = 12.0  # 0..24; drives the directional/sun angle
    ambient_music: str = ""  # friendly key resolved via the asset map (optional)

    def to_dict(self) -> dict[str, Any]:
        return {
            "fog_density": self.fog_density,
            "fog_color": self.fog_color.as_list(),
            "time_of_day": self.time_of_day,
            "ambient_music": self.ambient_music,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Atmosphere":
        if not d:
            return cls()
        return cls(
            fog_density=float(d.get("fog_density", 0.02)),
            fog_color=Vec3.from_any(d.get("fog_color")) if d.get("fog_color") is not None else Vec3(0.5, 0.5, 0.6),
            time_of_day=float(d.get("time_of_day", 12.0)),
            ambient_music=str(d.get("ambient_music", "")),
        )


# --------------------------------------------------------------------------- #
# The level
# --------------------------------------------------------------------------- #
@dataclass
class Level:
    """A complete level specification — the whole payload the bridge builds."""

    name: str = "Untitled"
    theme: str = "generic"  # e.g. ancient_temple, dark_forest, ruins
    description: str = ""  # free text / lore; the AI brain can fill this later
    player_start: Vec3 = field(default_factory=lambda: Vec3(0, 0, 120))
    placements: list[Placement] = field(default_factory=list)
    lights: list[Light] = field(default_factory=list)
    atmosphere: Atmosphere = field(default_factory=Atmosphere)
    schema_version: int = SCHEMA_VERSION

    # -- serialization ----------------------------------------------------- #
    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "name": self.name,
            "theme": self.theme,
            "description": self.description,
            "player_start": self.player_start.as_list(),
            "placements": [p.to_dict() for p in self.placements],
            "lights": [l.to_dict() for l in self.lights],
            "atmosphere": self.atmosphere.to_dict(),
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Level":
        version = int(d.get("schema_version", SCHEMA_VERSION))
        if version > SCHEMA_VERSION:
            raise ValueError(
                f"level uses schema_version {version} but this build only understands "
                f"{SCHEMA_VERSION}. Update Level Forge."
            )
        return cls(
            name=str(d.get("name", "Untitled")),
            theme=str(d.get("theme", "generic")),
            description=str(d.get("description", "")),
            player_start=Vec3.from_any(d.get("player_start")) if d.get("player_start") is not None else Vec3(0, 0, 120),
            placements=[Placement.from_dict(p) for p in d.get("placements", [])],
            lights=[Light.from_dict(l) for l in d.get("lights", [])],
            atmosphere=Atmosphere.from_dict(d.get("atmosphere", {})),
            schema_version=version,
        )

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_json(cls, text: str) -> "Level":
        return cls.from_dict(json.loads(text))

    def save(self, path: str | Path) -> None:
        Path(path).write_text(self.to_json(), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Level":
        return cls.from_json(Path(path).read_text(encoding="utf-8"))

    # -- validation -------------------------------------------------------- #
    def validate(self) -> list[str]:
        """Return a list of human-readable problems. Empty list = valid."""
        problems: list[str] = []
        if not self.name.strip():
            problems.append("level name is empty")
        for i, light in enumerate(self.lights):
            if light.type not in Light.VALID_TYPES:
                problems.append(
                    f"light[{i}] has type {light.type!r}; expected one of {Light.VALID_TYPES}"
                )
        seen: set[str] = set()
        for i, p in enumerate(self.placements):
            if not p.asset.strip():
                problems.append(f"placement[{i}] has an empty asset key")
            if p.name and p.name in seen:
                problems.append(f"placement[{i}] reuses actor name {p.name!r}")
            if p.name:
                seen.add(p.name)
        if not 0.0 <= self.atmosphere.time_of_day <= 24.0:
            problems.append(
                f"atmosphere.time_of_day is {self.atmosphere.time_of_day}; expected 0..24"
            )
        return problems


__all__ = [
    "SCHEMA_VERSION",
    "Vec3",
    "Rotator",
    "Placement",
    "Light",
    "Atmosphere",
    "Level",
]
