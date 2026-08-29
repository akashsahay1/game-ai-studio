"""
The pipeline's brain: turn a plain-English prompt into a validated Level.

    "a ruined jungle temple with a long torch-lit hall and a raised altar"
        --> forge.schema.Level  (ready for the Unreal bridge to build)

This is the "I write a prompt, the AI does the rest" step. It asks an LLM (free
local Ollama by default, or Claude) to emit a level as JSON that conforms to
forge.schema, using only the asset keys the project actually has. The response is
parsed, repaired if lightly malformed, and validated before we trust it.

CLI:
    python -m forge.generate "a ruined temple hall, torches, altar at the end" \
        -o forge/examples/generated.level.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Callable

from forge.schema import Level

_ASSET_MAP = Path(__file__).resolve().parent.parent / "ue_bridge" / "asset_map.json"


# --------------------------------------------------------------------------- #
# Prompt construction
# --------------------------------------------------------------------------- #
def _available_asset_keys(asset_map_path: Path = _ASSET_MAP) -> list[str]:
    """The mesh keys the bridge can actually resolve, so the LLM only uses real ones."""
    try:
        data = json.loads(asset_map_path.read_text(encoding="utf-8"))
        return [k for k in data.get("meshes", {}) if not k.startswith("_")]
    except Exception:  # noqa: BLE001 - a missing map shouldn't crash generation
        return ["floor", "wall", "pillar", "block", "altar", "torch"]


SYSTEM_PROMPT = """\
You are a level designer for Unreal Engine 5. You output ONE JSON object describing
a game level, and NOTHING else - no prose, no markdown fences.

Coordinate system (Unreal): X = forward, Y = right, Z = up, in CENTIMETERS. A human
is ~180 cm tall. Rotations are [pitch, yaw, roll] in degrees. Z in a placement is
where the BOTTOM of the object sits (0 = on the ground); the engine handles pivots.

The JSON schema is exactly:
{
  "schema_version": 1,
  "name": "<short level name>",
  "theme": "<one_word_theme>",
  "description": "<one or two sentences of mood/lore>",
  "player_start": [x, y, z],
  "placements": [
    {"asset": "<KEY>", "location": [x,y,z], "rotation": [p,y,r], "scale": [x,y,z], "name": "<unique>"}
  ],
  "lights": [
    {"type": "point|spot|directional", "location": [x,y,z], "rotation": [p,y,r],
     "intensity": <number>, "radius": <cm>, "color": [r,g,b], "name": "<unique>"}
  ],
  "atmosphere": {"fog_density": <0..0.05>, "fog_color": [r,g,b], "time_of_day": <0..24>, "ambient_music": ""}
}

Rules:
- "asset" MUST be one of the ALLOWED KEYS given by the user. Never invent a key.
- Do NOT place a "floor" - the environment already owns the ground. Build objects ON it (z=0).
- Colours are linear RGB 0..1. Torch/point lights are warm (e.g. [1.0,0.6,0.25]).
- Keep it coherent and walkable: leave open space around player_start; space objects sensibly
  (pillars ~600 cm apart, halls a few thousand cm long).
- rotation/scale/radius are optional; omit rather than guess wildly.
- Output ONLY the JSON object.\
"""


def build_user_prompt(prompt: str, keys: list[str]) -> str:
    return (
        f"ALLOWED KEYS (use only these for 'asset'): {', '.join(keys)}\n\n"
        f"Design this level:\n{prompt.strip()}\n\n"
        f"Return only the JSON object."
    )


# --------------------------------------------------------------------------- #
# Response parsing
# --------------------------------------------------------------------------- #
def extract_json(text: str) -> dict[str, Any]:
    """Pull the level object out of an LLM response.

    Models like to wrap JSON in ```fences``` or add a sentence of preamble. We strip
    fences, then take the outermost {...} block.
    """
    cleaned = text.strip()
    # Strip ```json ... ``` or ``` ... ``` fences.
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1).strip()
    # Take the outermost brace block.
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"no JSON object found in model output:\n{text[:400]}")
    blob = cleaned[start : end + 1]
    try:
        return json.loads(blob)
    except json.JSONDecodeError as exc:
        # One common repair: trailing commas before } or ].
        repaired = re.sub(r",(\s*[}\]])", r"\1", blob)
        try:
            return json.loads(repaired)
        except json.JSONDecodeError:
            raise ValueError(f"model output was not valid JSON: {exc}") from exc


def _coerce_to_allowed_keys(data: dict[str, Any], keys: set[str], fallback: str = "block") -> list[str]:
    """Replace any invented asset key with a fallback; return the list of swaps made."""
    swaps: list[str] = []
    for p in data.get("placements", []):
        asset = p.get("asset")
        if asset not in keys:
            swaps.append(f"{asset!r}->{fallback!r}")
            p["asset"] = fallback
    return swaps


def _coerce_light_types(data: dict[str, Any]) -> None:
    """Repair light types a smaller model gets wrong (e.g. it echoes the placeholder
    'point|spot|directional', or writes 'torch'/'sun'). Map to the nearest valid type."""
    for light in data.get("lights", []):
        t = str(light.get("type", "point")).lower()
        if t in ("point", "spot", "directional"):
            continue
        if "direction" in t or "sun" in t or "moon" in t:
            light["type"] = "directional"
        elif "spot" in t:
            light["type"] = "spot"
        else:  # 'torch', 'point|spot|directional', anything else -> a point light
            light["type"] = "point"


# --------------------------------------------------------------------------- #
# Generation
# --------------------------------------------------------------------------- #
def _default_client_generate() -> Callable[[str, str], str]:
    """Return a generate(prompt, system) callable, preferring free local Ollama."""
    try:
        from forge.ai.local_client import LocalAIClient

        client = LocalAIClient(model="llama3.1:8b")
        return lambda p, s: client.generate(p, system=s, temperature=0.6)
    except Exception as local_exc:  # noqa: BLE001
        try:
            from forge.ai.anthropic_client import AIClient

            client = AIClient()
            return lambda p, s: client.generate(p, system=s, temperature=0.6)
        except Exception as api_exc:  # noqa: BLE001
            raise RuntimeError(
                "No AI backend available. Install/run Ollama (`ollama pull llama3.1`) "
                f"or set ANTHROPIC_API_KEY. Local error: {local_exc}; API error: {api_exc}"
            )


def generate_level(
    prompt: str,
    generate: Callable[[str, str], str] | None = None,
    asset_map_path: Path = _ASSET_MAP,
) -> Level:
    """Prompt -> validated Level. `generate(user, system) -> str` is injectable for tests."""
    keys = _available_asset_keys(asset_map_path)
    gen = generate or _default_client_generate()

    raw = gen(build_user_prompt(prompt, keys), SYSTEM_PROMPT)
    data = extract_json(raw)

    swaps = _coerce_to_allowed_keys(data, set(keys))
    _coerce_light_types(data)
    level = Level.from_dict(data)

    problems = level.validate()
    if problems:
        raise ValueError("generated level failed validation: " + "; ".join(problems))
    if swaps:
        level.description = (level.description + f"  [asset fallbacks: {', '.join(swaps)}]").strip()
    return level


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a Level from a text prompt.")
    ap.add_argument("prompt", help="Plain-English description of the level to build.")
    ap.add_argument("-o", "--output", default="forge/examples/generated.level.json",
                    help="Where to write the level JSON.")
    args = ap.parse_args()

    print(f"Generating a level from: {args.prompt!r}\n(using the AI backend; this can take a minute)...")
    level = generate_level(args.prompt)
    Path(args.output).write_text(level.to_json(), encoding="utf-8")
    print(
        f"\nDone: {level.name!r} - {len(level.placements)} placements, {len(level.lights)} lights.\n"
        f"Wrote {args.output}\n\nBuild it in Unreal with:\n"
        f'  build_level.build(r"{Path(args.output).resolve()}")'
    )


if __name__ == "__main__":
    main()
