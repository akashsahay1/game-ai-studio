"""
Level Forge — a level creator for Unreal Engine 5.

You author and tweak levels in The Creator; the Unreal bridge assembles them into
real, photoreal UE5 levels so you never hand-place assets in the editor.

Package layout:
    forge.schema      the Level spec (the contract between Creator and bridge)
    forge.ai          the AI brain (local Ollama + Claude) for lore/dialogue/design
    forge.examples    sample level.json files
    ../ue_bridge              the bridge that runs inside UE5 (build_level.py, asset_map.json)
"""

from forge.schema import Level, Placement, Light, Atmosphere, Vec3, Rotator

__all__ = ["Level", "Placement", "Light", "Atmosphere", "Vec3", "Rotator"]
__version__ = "0.1.0"
