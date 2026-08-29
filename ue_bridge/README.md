# The Unreal Bridge

`build_level.py` runs **inside Unreal Engine 5.4+**, not from your OS terminal. It
reads a `level.json` and assembles the level. `asset_map.json` maps the friendly keys
used in levels to real Unreal asset paths.

## One-time editor setup
1. **Edit → Plugins**, enable **"Python Editor Script Plugin"**, restart the editor.
2. Open a level you're happy to build into (the bridge only touches its own
   `ForgeGenerated` outliner folder).

## Run it
In the **Output Log** command box, set the dropdown from **Cmd** to **Python**:

```python
import sys; sys.path.append(r"C:\Users\Akash\Desktop\thelosttemple\ue_bridge")
import build_level
build_level.build(r"C:\Users\Akash\Desktop\thelosttemple\forge\examples\lost_temple.level.json")
```

Re-run the last line to rebuild after editing the JSON. `build()` clears its previous
build first, so you never get duplicates.

## Greybox vs. real assets
Out of the box every key in `asset_map.json` points at an engine primitive, so levels
build as grey blockouts with **zero Fab setup**. Once you import free Fab/Megascans
packs into your Unreal project, repoint a key's `path` to the imported mesh, e.g.:

```json
"pillar": { "path": "/Game/Megascans/temple_pillar_01/S_temple_pillar_01", "default_scale": [1, 1, 1] }
```

Unresolved keys fall back to a grey cube and log a warning — a level always builds.
