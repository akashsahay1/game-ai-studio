"""
THE UNREAL BRIDGE — runs INSIDE Unreal Engine 5 (5.4+), not from your OS shell.

It reads a level.json produced by The Creator and assembles a real level: places
meshes, adds lights, drops a player start, and sets the atmosphere. Every actor it
creates goes into a world-outliner folder called "ForgeGenerated"; on each run it
clears that folder first, so rebuilding a level is idempotent and never disturbs
anything else in your map.

HOW TO RUN (inside the Unreal Editor):
    1. Edit > Plugins > enable "Python Editor Script Plugin", restart the editor.
    2. Open (or make) a level you're happy to build into.
    3. Open the Output Log's command box, switch it to "Cmd" > "Python", and run:

           import sys; sys.path.append(r"C:\\Users\\Akash\\Desktop\\thelosttemple\\ue_bridge")
           import build_level
           build_level.build(r"C:\\Users\\Akash\\Desktop\\thelosttemple\\forge\\examples\\lost_temple.level.json")

    Re-run that last line any time to rebuild after you tweak the JSON.

This module has ZERO dependency on the `forge` package — it only needs `unreal`
and the standard library — so it stays runnable in the editor's bare interpreter.
"""

from __future__ import annotations

import json
import math
import os

try:
    import unreal  # provided by the Unreal editor's Python runtime
except ImportError:  # pragma: no cover - lets the file be imported/linted outside UE
    unreal = None

FORGE_FOLDER = "ForgeGenerated"
_DEFAULT_ASSET_MAP = os.path.join(os.path.dirname(__file__), "asset_map.json")


# --------------------------------------------------------------------------- #
# Small helpers so version churn in the UE API fails loud but localized.
# --------------------------------------------------------------------------- #
def _require_unreal():
    if unreal is None:
        raise RuntimeError(
            "The `unreal` module is unavailable. Run this INSIDE the Unreal Editor's "
            "Python console, not from your OS terminal."
        )


def _log(msg: str) -> None:
    if unreal is not None:
        unreal.log(f"[Forge] {msg}")
    else:
        print(f"[Forge] {msg}")


def _warn(msg: str) -> None:
    if unreal is not None:
        unreal.log_warning(f"[Forge] {msg}")
    else:
        print(f"[Forge][warn] {msg}")


def _actor_subsystem():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


# --------------------------------------------------------------------------- #
# Asset map
# --------------------------------------------------------------------------- #
def _load_asset_map(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if "meshes" not in data:
        raise ValueError(f"asset map {path} has no 'meshes' section")
    return data


def _resolve_mesh(asset_map: dict, key: str):
    """Return (StaticMesh, default_scale_list) for a friendly key, or fallback."""
    entry = asset_map.get("meshes", {}).get(key)
    if entry is None:
        fallback = asset_map.get("fallback_mesh", "/Engine/BasicShapes/Cube")
        _warn(f"asset key {key!r} not in map; using fallback {fallback}")
        mesh = unreal.load_asset(fallback)
        return mesh, [1.0, 1.0, 1.0]
    mesh = unreal.load_asset(entry["path"])
    if mesh is None:
        _warn(f"could not load {entry['path']!r} for key {key!r}; skipping")
    return mesh, entry.get("default_scale", [1.0, 1.0, 1.0])


# --------------------------------------------------------------------------- #
# Clearing a previous build
# --------------------------------------------------------------------------- #
def _clear_forge_actors() -> int:
    subsys = _actor_subsystem()
    removed = 0
    for actor in subsys.get_all_level_actors():
        try:
            if str(actor.get_folder_path()) == FORGE_FOLDER:
                subsys.destroy_actor(actor)
                removed += 1
        except Exception as exc:  # noqa: BLE001 - one bad actor shouldn't abort the sweep
            _warn(f"could not inspect/destroy an actor: {exc}")
    return removed


def _find_existing(cls) -> list:
    """The level's OWN actors of a class (excluding anything Forge made).

    Used so we reuse the sun/sky/fog a level already ships with instead of
    stacking duplicates on top — duplicates cause the "multiple directional
    lights" warning and can darken the view to black.
    """
    out = []
    for actor in _actor_subsystem().get_all_level_actors():
        try:
            if isinstance(actor, cls) and str(actor.get_folder_path()) != FORGE_FOLDER:
                out.append(actor)
        except Exception:  # noqa: BLE001
            pass
    return out


# --------------------------------------------------------------------------- #
# Spawners
# --------------------------------------------------------------------------- #
def _vec(lst) -> "unreal.Vector":
    return unreal.Vector(float(lst[0]), float(lst[1]), float(lst[2]))


def _rot(lst) -> "unreal.Rotator":
    # JSON order is [pitch, yaw, roll]; unreal.Rotator(pitch, yaw, roll)
    return unreal.Rotator(float(lst[0]), float(lst[1]), float(lst[2]))


def _place_folder(actor, label: str) -> None:
    try:
        actor.set_folder_path(FORGE_FOLDER)
    except Exception:  # noqa: BLE001
        pass
    if label:
        try:
            actor.set_actor_label(label)
        except Exception:  # noqa: BLE001
            pass


def _spawn_mesh(asset_map: dict, placement: dict, index: int) -> bool:
    key = placement["asset"]
    mesh, default_scale = _resolve_mesh(asset_map, key)
    if mesh is None:
        return False

    loc = _vec(placement.get("location", [0, 0, 0]))
    rot = _rot(placement.get("rotation", [0, 0, 0]))
    subsys = _actor_subsystem()
    actor = subsys.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
    if actor is None:
        _warn(f"failed to spawn StaticMeshActor for {key!r}")
        return False

    try:
        actor.static_mesh_component.set_static_mesh(mesh)
    except Exception as exc:  # noqa: BLE001
        _warn(f"could not assign mesh for {key!r}: {exc}")

    # Final scale = per-placement scale * the asset's default scale.
    ps = placement.get("scale", [1, 1, 1])
    final_scale = unreal.Vector(
        float(ps[0]) * float(default_scale[0]),
        float(ps[1]) * float(default_scale[1]),
        float(ps[2]) * float(default_scale[2]),
    )
    actor.set_actor_scale3d(final_scale)

    # Base-align: the JSON z is where the BOTTOM of the object sits. Engine
    # primitives have a CENTER pivot, so without this a pillar would be half-buried
    # in the ground. We look up the mesh's own half-height and lift by that * scale.
    half_height = 50.0  # BasicShapes are 100 cm tall
    try:
        half_height = float(mesh.get_bounds().box_extent.z)
    except Exception:  # noqa: BLE001
        try:
            bb = mesh.get_bounding_box()
            half_height = float((bb.max.z - bb.min.z) / 2.0)
        except Exception:  # noqa: BLE001
            pass
    grounded = unreal.Vector(loc.x, loc.y, loc.z + half_height * float(final_scale.z))
    try:
        actor.set_actor_location(grounded, False, False)
    except Exception:  # noqa: BLE001
        pass

    _place_folder(actor, placement.get("name") or f"{key}_{index}")
    return True


def _spawn_light(light: dict, index: int) -> bool:
    ltype = str(light.get("type", "point")).lower()
    cls_by_type = {
        "point": unreal.PointLight,
        "spot": unreal.SpotLight,
        "directional": unreal.DirectionalLight,
    }
    comp_attr_by_type = {
        "point": "point_light_component",
        "spot": "spot_light_component",
        "directional": "directional_light_component",
    }
    if ltype not in cls_by_type:
        _warn(f"light[{index}] has unknown type {ltype!r}; skipping")
        return False

    loc = _vec(light.get("location", [0, 0, 0]))
    rot = _rot(light.get("rotation", [0, 0, 0]))
    actor = _actor_subsystem().spawn_actor_from_class(cls_by_type[ltype], loc, rot)
    if actor is None:
        _warn(f"failed to spawn {ltype} light")
        return False

    comp = getattr(actor, comp_attr_by_type[ltype], None)
    if comp is not None:
        try:
            comp.set_intensity(float(light.get("intensity", 5000.0)))
        except Exception as exc:  # noqa: BLE001
            _warn(f"could not set intensity on {ltype} light: {exc}")
        color = light.get("color", [1, 1, 1])
        try:
            comp.set_light_color(unreal.LinearColor(float(color[0]), float(color[1]), float(color[2]), 1.0))
        except Exception:  # noqa: BLE001 - signature differs across versions; non-fatal
            pass

        # Bound each light's reach so it doesn't wash the whole scene.
        try:
            comp.set_editor_property("attenuation_radius", float(light.get("radius", 1500.0)))
        except Exception:  # noqa: BLE001
            pass

        # Small point lights are fill/atmosphere, not hero shadow-casters. Turning
        # their shadows off stops the flicker you get from many overlapping dynamic
        # shadowed lights as the camera moves. (Spot lights keep their shadow.)
        if ltype == "point":
            try:
                comp.set_editor_property("cast_shadows", False)
            except Exception:  # noqa: BLE001
                pass

    _place_folder(actor, light.get("name") or f"{ltype}_light_{index}")
    return True


def _spawn_player_start(location) -> None:
    loc = _vec(location)
    actor = _actor_subsystem().spawn_actor_from_class(unreal.PlayerStart, loc, unreal.Rotator(0, 0, 0))
    if actor is not None:
        _place_folder(actor, "PlayerStart")


def _apply_atmosphere(atmo: dict) -> None:
    """Set mood, but never fight the lighting a level already has.

    If the level ships with a sun / sky light / height fog (most UE templates do),
    we leave those alone and let them light the scene. We only add the missing
    pieces — so a blank level still gets lit, and a normal level stays clean.
    """
    subsys = _actor_subsystem()

    # --- Height fog: reuse the level's own; only add a LIGHT one if none exists. ---
    if _find_existing(unreal.ExponentialHeightFog):
        _log("reusing the level's existing height fog")
    else:
        fog = subsys.spawn_actor_from_class(
            unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
        )
        if fog is not None:
            comp = getattr(fog, "exponential_height_fog_component", None) or getattr(fog, "component", None)
            if comp is not None:
                try:
                    # Clamp density low so "mood" never becomes a grey-out.
                    density = min(float(atmo.get("fog_density", 0.01)), 0.02)
                    comp.set_editor_property("fog_density", density)
                    fc = atmo.get("fog_color", [0.5, 0.5, 0.55])
                    comp.set_editor_property(
                        "fog_inscattering_luminance",
                        unreal.LinearColor(float(fc[0]), float(fc[1]), float(fc[2]), 1.0),
                    )
                except Exception as exc:  # noqa: BLE001
                    _warn(f"could not configure fog: {exc}")
            _place_folder(fog, "Atmosphere_Fog")

    # --- Sun: reuse the level's directional light if present (avoids the
    #     "multiple directional lights" warning); otherwise add one. ---
    tod = float(atmo.get("time_of_day", 12.0))
    # Keep the sun between 10 and 80 degrees so it's never fully horizontal (dim).
    pitch = -max(10.0, min(80.0, (1.0 - abs(tod - 12.0) / 6.0) * 90.0))
    if _find_existing(unreal.DirectionalLight):
        _log("reusing the level's existing sun (directional light)")
    else:
        sun = subsys.spawn_actor_from_class(
            unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(pitch, 45.0, 0.0)
        )
        if sun is not None:
            comp = getattr(sun, "directional_light_component", None)
            if comp is not None:
                try:
                    daylight = max(0.35, math.sin(math.radians(-pitch)))
                    comp.set_intensity(10.0 * daylight)
                except Exception:  # noqa: BLE001
                    pass
            _place_folder(sun, "Atmosphere_Sun")

    # --- Sky light so shadows aren't pitch black (reuse if present). ---
    if _find_existing(unreal.SkyLight):
        _log("reusing the level's existing sky light")
    else:
        sky = subsys.spawn_actor_from_class(
            unreal.SkyLight, unreal.Vector(0, 0, 800), unreal.Rotator(0, 0, 0)
        )
        if sky is not None:
            comp = getattr(sky, "sky_light_component", None)
            if comp is not None:
                try:
                    comp.set_intensity(1.0)
                except Exception:  # noqa: BLE001
                    pass
            _place_folder(sky, "Atmosphere_SkyLight")

    # --- Lock exposure. Without this, Unreal's auto "eye adaptation" keeps
    #     re-brightening/-darkening as you move toward or away from lights, which
    #     reads as flicker. A level-wide post-process volume with a fixed exposure
    #     stops that dead. Skip if the level already has one. ---
    if _find_existing(unreal.PostProcessVolume):
        _log("reusing the level's existing post-process volume")
    else:
        ppv = subsys.spawn_actor_from_class(
            unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
        )
        if ppv is not None:
            try:
                ppv.set_editor_property("unbound", True)     # affect the whole level, not a box
                ppv.set_editor_property("priority", 1000.0)  # outrank any other volume
                ppv.set_editor_property("blend_weight", 1.0)
            except Exception as exc:  # noqa: BLE001
                _warn(f"could not set post-process volume bounds: {exc}")
            try:
                settings = ppv.get_editor_property("settings")
                # (1) Lock GLOBAL auto-exposure: min == max means adaptation can't move.
                settings.set_editor_property("override_auto_exposure_min_brightness", True)
                settings.set_editor_property("override_auto_exposure_max_brightness", True)
                settings.set_editor_property("auto_exposure_min_brightness", 1.0)
                settings.set_editor_property("auto_exposure_max_brightness", 1.0)
                # (2) Neutralize LOCAL exposure (scale 1.0 = off). This is the one that
                #     pulses brightness as you move near bright torches -> the flicker.
                settings.set_editor_property("override_local_exposure_highlight_contrast_scale", True)
                settings.set_editor_property("override_local_exposure_shadow_contrast_scale", True)
                settings.set_editor_property("local_exposure_highlight_contrast_scale", 1.0)
                settings.set_editor_property("local_exposure_shadow_contrast_scale", 1.0)
                ppv.set_editor_property("settings", settings)
                _log("locked exposure (global + local) via post-process volume")
            except Exception as exc:  # noqa: BLE001
                _warn(f"could not lock exposure on post-process volume: {exc}")
            _place_folder(ppv, "Atmosphere_PostProcess")


# --------------------------------------------------------------------------- #
# Public entry point
# --------------------------------------------------------------------------- #
def build(level_json_path: str, asset_map_path: str | None = None) -> dict:
    """
    Build a level into the CURRENT editor world from a level.json file.

    Returns a small summary dict. Safe to call repeatedly: it clears whatever it
    built last (the ForgeGenerated folder) before rebuilding.
    """
    _require_unreal()
    asset_map_path = asset_map_path or _DEFAULT_ASSET_MAP

    with open(level_json_path, "r", encoding="utf-8") as fh:
        level = json.load(fh)
    asset_map = _load_asset_map(asset_map_path)

    _log(f"[bridge v2] building level {level.get('name', '?')!r} (theme={level.get('theme', '?')})")

    cleared = _clear_forge_actors()
    if cleared:
        _log(f"cleared {cleared} actor(s) from a previous build")

    placed = 0
    for i, p in enumerate(level.get("placements", [])):
        if _spawn_mesh(asset_map, p, i):
            placed += 1

    lit = 0
    for i, light in enumerate(level.get("lights", [])):
        if _spawn_light(light, i):
            lit += 1

    _apply_atmosphere(level.get("atmosphere", {}))
    _spawn_player_start(level.get("player_start", [0, 0, 120]))

    summary = {"placements": placed, "lights": lit, "cleared": cleared}
    _log(
        f"done: {placed} mesh(es), {lit} light(s) placed, plus atmosphere + player start. "
        f"Press Play to walk it."
    )
    return summary


if __name__ == "__main__":
    # Allow: py "build_level.py"  with the level path in an env var.
    env_level = os.environ.get("FORGE_LEVEL")
    if not env_level:
        _warn(
            "Run inside the UE Python console as build_level.build(<path>), or set the "
            "FORGE_LEVEL environment variable before launching this script."
        )
    else:
        build(env_level, os.environ.get("FORGE_ASSET_MAP"))
