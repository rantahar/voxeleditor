"""Tests for colour palettes, merging and compound buildings."""

import random

from voxeleditor.entities.building import Building
from voxeleditor.entities.compound_building import CompoundBuilding
from voxeleditor.palettes import PALETTES, vary
from voxeleditor.voxels import VoxelMap


def channel_distance(a: str, b: str) -> int:
    """Largest per-channel difference between two hex colours."""
    return max(abs(int(a[i : i + 2], 16) - int(b[i : i + 2], 16)) for i in (0, 2, 4))


def test_vary_stays_near_base():
    rng = random.Random(1)
    assert vary("4a8a3a", rng, 0) == "4a8a3a"
    for _ in range(50):
        assert channel_distance(vary("4a8a3a", rng, 0.06), "4a8a3a") < 60


def test_palette_building_uses_palette_colours_and_is_reproducible():
    green = PALETTES["green"]
    b = Building.random(5, green)
    assert channel_distance(str(b.wall_color), green.colors["primary"]) < 60
    assert Building.random(5, green).build().cells == b.build().cells


def test_merge_offsets_and_overwrites():
    a, b = VoxelMap(), VoxelMap()
    a.set(1, 0, 0, "000000")
    b.set(0, 0, 0, "ffffff")
    a.merge(b, (1, 0, 0))
    assert a.cells == {(1, 0, 0): "ffffff"}
    assert a.bounds() == ((1, 0, 0), (1, 0, 0))


def test_compound_parts_overlap():
    compound = CompoundBuilding.random(4)
    first, (fx, fy, _) = compound.parts[0]
    assert len(compound.parts) >= 2
    for part, (ox, oy, _) in compound.parts[1:]:
        assert ox < fx + first.width + part.width and oy < fy + first.depth + part.depth
    assert len(compound.build()) > 0
