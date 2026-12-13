# Voxel entity scripts

[Claude Opus 5.5] Python scripts that build voxel models of game entities
and save them in Goxel's text format, ready for File > Import > text in
[Goxel](https://goxel.xyz). Early stage: one entity, a cube.

## Usage

```bash
uv sync
uv run python -m voxeleditor.entities.cube cube.txt --size 8 --color c08040
```

## Tests

```bash
uv run pytest -q
```
