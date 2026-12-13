"""Voxel model scripts: build game entities as Goxel text files.

Entity scripts live in `voxeleditor.entities`; each builds a `VoxelMap` model
and saves it in Goxel's text format (one `X Y Z RRGGBB` line per voxel).
"""

from voxeleditor.voxels import VoxelMap

__all__ = ["VoxelMap"]
