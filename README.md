# Level Forge

**A level creator for Unreal Engine 5.** You lay out and tweak game levels in a
simple tool. The Unreal bridge does the grunt-work — placing assets, lights, fog,
music, and a player start — so you never hand-build scenes in Unreal's editor.

> **What this is not:** a magic "AAA game generator." No tool generates a AAA game
> from a prompt. The AAA *look* comes from Unreal 5's renderer (Lumen/Nanite) plus
> free Fab/Megascans assets. Level Forge's job is to spare you the manual scene
> assembly and let you iterate on layout and mood fast.

## How it works

```
┌─────────────────┐     level.json      ┌──────────────────┐
│  THE CREATOR    │  ─────────────────▶ │  UNREAL BRIDGE   │
│  (author/tweak) │   layout + mood     │  (Python in UE5) │
└─────────────────┘                     │  places meshes,  │
        ▲                               │  lights, fog,    │
   ┌────┴─────┐   lore / dialogue       │  player start    │
   │ AI BRAIN │   / puzzle design       │ → playable level │
   └──────────┘                         └──────────────────┘
                                                 ▲
                                        ┌────────┴────────┐
                                        │  ASSET MAP      │ friendly key → UE path
                                        │ (your Fab packs)│ (falls back to greybox)
                                        └─────────────────┘
```

A **level** is just data (`forge/schema.py`): a theme, placed objects, lights, a
player start, and atmosphere. The Creator writes it; the bridge reads it. Assets are
referenced by **friendly keys** ("floor", "pillar", "torch") that the asset map
resolves to real Unreal assets — so a level builds even before you've imported any
Fab content (it uses grey engine primitives as a fallback).

## The one-time asset setup (the honest catch)

Fab has no download API, so you import free packs **once**, by hand, inside Unreal.
After that, Level Forge places them for you forever. Until you do, everything builds
in **greybox mode** using engine primitives — great for laying out and testing.

## Try the proof-of-pipeline (works today, zero Fab setup)

1. In Unreal 5.4+: **Edit → Plugins → enable "Python Editor Script Plugin"**, restart.
2. Open any level you're happy to build into.
3. Output Log → command box → switch **Cmd** to **Python**, run:

   ```python
   import sys; sys.path.append(r"C:\Users\Akash\Desktop\thelosttemple\ue_bridge")
   import build_level
   build_level.build(r"C:\Users\Akash\Desktop\thelosttemple\forge\examples\lost_temple.level.json")
   ```

4. A pillared temple hall with torch-lit fog appears (in a `ForgeGenerated` outliner
   folder). Press **Play** to walk it. Re-run line 3 after editing the JSON to rebuild.

## Project layout

```
forge/
  schema.py                 the Level spec (Creator ⇄ bridge contract)
  ai/                       the AI brain (local Ollama + Claude) — for later phases
  examples/
    lost_temple.level.json  sample greybox level
ue_bridge/
  build_level.py            THE BRIDGE — runs inside UE5
  asset_map.json            friendly key → UE asset path (greybox by default)
docs/
  ARCHITECTURE.md           the plan, phases, and design decisions
```

## Roadmap

- [x] **Phase 1 — Prove the pipeline:** level schema + Unreal bridge (greybox). ← *you are here*
- [ ] **Phase 2 — Asset registry:** register/tag your imported free Fab packs.
- [ ] **Phase 3 — The Creator UI:** theme picker, top-down layout, palette, mood sliders.
- [ ] **Phase 4 — AI design assist:** LLM lore/dialogue/puzzles tied to a level.
- [ ] **Phase 5 — Polish:** atmosphere presets, first-person controller, music.

See `docs/ARCHITECTURE.md` for the full reasoning.
