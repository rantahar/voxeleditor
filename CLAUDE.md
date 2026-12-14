# Voxel models: project instructions

Project-specific rules. Global rules (rote mode, code style, environment)
come from `~/.claude/CLAUDE.md` and `~/AGENTS.md`.

## Goal

The main purpose of this repo is testing the workflow: rote mode from
`~/.claude/CLAUDE.md` (user directs, learned behaviour becomes rote, surprises
become rules). The code is the test subject, so how the work goes matters
as much as the product.

The product: scripts that build voxel models of game entities (bots,
spiders, cars, tanks, buildings, trees, ...) with variations. The code exists
mainly to make it easy for an LLM to make new models. Goxel (Linux native)
displays and edits the results; there is no editor of our own (an earlier
one was deleted). Buildings get a base script that other building scripts
inherit from. Scope: testing generators and making asset files offline;
generating whole maps at runtime belongs to a game engine, not this repo.

The default look is cartoony: saturated, bright colours, darks that stay
coloured. Colours are parameters: plain colour palettes, varied around their base
colours per object. Each entity kind chooses which palettes suit it (trees
never use orange). Shapes may later vary in the same way (e.g. an "organic"
building shape). Existing objects can be combined (e.g. overlapping
buildings).

## Stack

- Python, pure PyPI, no runtime dependencies: uv project (`.venv/`), run
  everything with `uv run`.
- Output: Goxel text format, one `X Y Z RRGGBB` line per voxel after `#`
  header lines (Goxel `src/formats/txt.c`). Goxel imports it via
  File > Import > text. Integer coordinates, z up assumed, no alpha.

## Layout

- `src/voxeleditor/voxels.py` — `VoxelMap`: sparse model (`set`, `remove`,
  `fill_box`, `merge(other, offset)`, `bounds`, `to_goxel_txt`,
  `save`); colours as hex or RGB tuples. `OUTPUT_DIR` = `output/`.
- `src/voxeleditor/palettes.py` — `Palette` (base colour per role: primary,
  secondary, dark, accent, glow; `pick(role, rng)` varies per object),
  `PALETTES` (green, orange), `vary(color, rng, amount)`.
- `src/voxeleditor/cli.py` — `run_entity_cli`: shared `[OUT] [--seed N]
  [--palette P]` command line; `palettes=` sets which palettes an entity
  accepts (building palettes by default).
- `src/voxeleditor/entities/` — one module per entity kind, each with
  `build(...) -> VoxelMap` and a `main()` CLI. Run:
  `uv run python -m voxeleditor.entities.<name> [OUT, default output/<name>.txt] [options]`.
  - `building.py` — `Building` dataclass, the base for all buildings:
    parameters, `random(seed, palette)` / `random_params(rng)` for
    variation, `palette_colors` maps palette roles to colour parameters,
    `build()` running `add_walls`, `add_floor_slabs`, `add_windows`,
    `add_door`, `add_roof`, `add_chimney`; helpers `paint_wall`,
    `window_starts`, `door_span`; `main()` classmethod is the CLI for every
    subclass. x along the front (y = 0), z up.
  - `bot_building.py` — `BotBuilding(Building)`: example style; overrides
    colours, `random_params`, `palette_colors`, `add_windows`, `add_roof`.
  - `compound_building.py` — `CompoundBuilding`: overlapping `Building`
    parts with offsets, merged lowest roof first; `random(seed, palette,
    style)`.
  - `tree.py` — `Tree`: leafy tree from a recursive branching skeleton
    (`skeleton()`, `tips()`), leaf clumps at the tips; random size, smaller
    trees fewer branch levels; own `TREE_PALETTES` (bark / leaves /
    leaves_light).
- `tests/` — pytest.

## Commands

- Tests: `uv run pytest -q`

## Learned rules (project-specific)

Format: `- **Rule.** Surprise: what happened that the user did not mean.`

(none yet)
