"""Cube entity: a solid single-colour cube standing on the ground (z = 0).

Run: `uv run python -m voxeleditor.entities.cube [OUT] [--size N] [--color HEX]`
"""

import argparse

from voxeleditor.voxels import OUTPUT_DIR, Color, VoxelMap

DEFAULT_SIZE = 8
DEFAULT_COLOR = "c08040"
DEFAULT_OUTPUT = OUTPUT_DIR / "cube.txt"


def build(size: int = DEFAULT_SIZE, color: Color = DEFAULT_COLOR) -> VoxelMap:
    """Build a solid cube with its lower corner at the origin.

    Args:
        size: Edge length in voxels.
        color: Colour of every voxel.

    Returns:
        The cube model.
    """
    model = VoxelMap()
    model.fill_box((0, 0, 0), (size - 1, size - 1, size - 1), color)
    return model


def main() -> None:
    """Parse command-line options and save the cube as a Goxel text file."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", nargs="?", default=DEFAULT_OUTPUT)
    parser.add_argument("--size", type=int, default=DEFAULT_SIZE)
    parser.add_argument("--color", default=DEFAULT_COLOR)
    args = parser.parse_args()
    build(args.size, args.color).save(args.output)
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
