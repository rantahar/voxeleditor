"""Entity scripts: each module builds one kind of game entity.

Every entity module has a `build(...)` function returning a `VoxelMap` model
and can be run as a script to save it, e.g.
`uv run python -m voxeleditor.entities.cube cube.txt`.
"""
