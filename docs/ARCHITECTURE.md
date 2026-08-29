# Architecture & Plan

## The pivot (why this repo was reset)

The project began as an "AI game generator" promising to replace a 20–50 person AAA
studio for $0. That target is not achievable: a single machine running local models
cannot generate a AAA game. Chasing it produced sprawl — two GUIs, a bundled Godot,
3D/2D "agent" generators, and ~30KB of vision docs — none of which produced a good
game. So we reset hard and re-aimed at something real.

## The real goal

Let the author build **mature, photoreal Unreal 5 levels** without learning Unreal's
editor or hand-placing assets. The AAA look comes from **UE5's renderer + Fab/Megascans
assets**, which are free for Unreal. Level Forge removes the manual assembly.

## Division of labor (who does what)

| Concern            | Owner                | Why                                          |
|--------------------|----------------------|----------------------------------------------|
| Photoreal visuals  | Unreal 5 + Fab       | Renderer + real assets; AI can't beat these. |
| Scene assembly     | The Unreal bridge    | Python editor scripting — fully automatable. |
| Layout & mood      | The Creator (app)    | Fast iteration in a friendly tool.           |
| Lore/dialogue/design | The AI brain (LLM) | The one thing an LLM is genuinely good at.   |
| Asset licensing/import | You, once        | Fab has no API; import free packs by hand.   |

## The contract: `forge/schema.py`

A `Level` is dependency-free data: name, theme, `player_start`, `placements`,
`lights`, `atmosphere`. Objects reference assets by **friendly key**, not UE path, so
the Creator never needs to know Unreal's content tree, and levels are portable text
(JSON) that round-trips losslessly. `Level.validate()` returns human-readable problems.

Coordinates follow Unreal: X forward, Y right, Z up, centimeters; rotations are
(pitch, yaw, roll) degrees.

## The bridge: `ue_bridge/build_level.py`

Runs **inside** UE5's Python (imports only `unreal` + stdlib). It:

1. Clears the `ForgeGenerated` outliner folder (idempotent rebuilds; never touches
   your other actors).
2. Places each mesh, resolving keys through `ue_bridge/asset_map.json` (grey primitive
   fallback so it works with zero Fab content).
3. Adds lights, fog, a sun angled from `time_of_day`, a sky light, and a player start.

Written defensively: UE's Python API shifts between versions, so per-actor failures
warn and continue rather than aborting the whole build. Targets UE 5.4+.

## The asset map: `ue_bridge/asset_map.json`

`friendly key → { path, default_scale }`. Ships pointing at `/Engine/BasicShapes/*`
so everything is greybox-testable immediately. Phase 2 builds tooling to help you
register imported Fab packs and repoint these keys.

## Phases

1. **Prove the pipeline (done):** schema + bridge + example, greybox. The make-or-break
   test is simply: does the bridge build the example level in *your* UE5 install?
2. **Asset registry:** scan/tag imported content; friendly-key ⇄ UE path management.
3. **The Creator UI:** theme picker, top-down layout canvas, prop/light/music palette,
   mood sliders, live 2D preview, export to `level.json`.
4. **AI design assist:** wire `forge.ai` so the LLM writes lore/dialogue/puzzles for a
   level and can suggest placements ("fill this room with atmospheric props").
5. **Polish:** atmosphere presets, a first-person controller template, ambient music,
   iterate toward a shippable *Lost Temple* vertical slice.

## Open decisions (revisit as we build)

- **Creator UI tech:** desktop (customtkinter/PySide) vs. a local web UI. Deferred to
  Phase 3; the schema is UI-agnostic on purpose.
- **Live tweak-in-editor:** Phase 1 rebuilds on demand. A true live loop would need a
  UE editor plugin — a bigger lift, considered only if the rebuild flow proves too slow.
- **Local model vs. Claude:** both clients exist in `forge.ai`; choose per task in Phase 4.
