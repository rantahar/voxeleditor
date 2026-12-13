"""Tests for the voxel model and its Goxel text output."""

import pytest

from voxeleditor.entities import cube
from voxeleditor.voxels import VoxelMap, to_hex


def test_to_hex_accepts_strings_and_tuples():
    assert to_hex("#FF8000") == "ff8000"
    assert to_hex((255, 128, 0)) == "ff8000"
    with pytest.raises(ValueError):
        to_hex("ff80")
    with pytest.raises(ValueError):
        to_hex((256, 0, 0))


def test_goxel_txt_lines():
    model = VoxelMap()
    model.set(1, -2, 3, (0, 15, 255))
    lines = model.to_goxel_txt().splitlines()
    assert all(line.startswith("#") for line in lines[:3])
    assert lines[3:] == ["1 -2 3 000fff"]


def test_cube_has_size_cubed_voxels(tmp_path):
    model = cube.build(size=3, color="123456")
    assert len(model) == 27
    out = tmp_path / "cube.txt"
    model.save(out)
    assert len(out.read_text().splitlines()) == 3 + 27
