"""Voxel model: a sparse set of coloured voxels, saved as Goxel text.

Goxel's text format (src/formats/txt.c in the Goxel repo) is three `#`
header lines and then one `X Y Z RRGGBB` line per voxel, colour as lowercase
hex. Goxel imports it with File > Import > text.
"""

from pathlib import Path

OUTPUT_DIR = Path("output")
GOXEL_HEADER = "# Goxel txt, written by voxeleditor\n# One line per voxel\n# X Y Z RRGGBB\n"

Color = str | tuple[int, int, int]
Point = tuple[int, int, int]


def to_hex(color: Color) -> str:
    """Normalise a colour to lowercase `rrggbb`.

    Args:
        color: Hex string (`"ff8000"` or `"#FF8000"`) or an (r, g, b) tuple
            of 0..255 integers.

    Returns:
        The colour as six lowercase hex digits.

    Raises:
        ValueError: If the colour is malformed or out of range.
    """
    if isinstance(color, str):
        text = color.removeprefix("#").lower()
        if len(text) != 6 or any(c not in "0123456789abcdef" for c in text):
            raise ValueError(f"bad hex colour: {color!r}")
        return text
    if len(color) != 3 or any(not 0 <= c <= 255 for c in color):
        raise ValueError(f"bad RGB colour: {color!r}")
    return "".join(f"{c:02x}" for c in color)


class VoxelMap:
    """A sparse voxel model mapping integer (x, y, z) positions to colours."""

    def __init__(self) -> None:
        self.cells: dict[Point, str] = {}

    def set(self, x: int, y: int, z: int, color: Color) -> None:
        """Place a voxel, replacing any voxel already at that position."""
        self.cells[(x, y, z)] = to_hex(color)

    def remove(self, x: int, y: int, z: int) -> None:
        """Remove the voxel at a position, if there is one."""
        self.cells.pop((x, y, z), None)

    def fill_box(self, start: Point, end: Point, color: Color) -> None:
        """Fill an axis-aligned box of voxels.

        Args:
            start: One corner, inclusive.
            end: The opposite corner, inclusive; corners may come in any order.
            color: Colour for every voxel in the box.
        """
        hex_color = to_hex(color)
        lo = [min(a, b) for a, b in zip(start, end)]
        hi = [max(a, b) for a, b in zip(start, end)]
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    self.cells[(x, y, z)] = hex_color

    def merge(self, other: "VoxelMap", offset: Point = (0, 0, 0)) -> None:
        """Copy another model into this one, shifted by an offset.

        Voxels of `other` replace voxels already at the same position, so
        merge parts in order from background to foreground.
        """
        dx, dy, dz = offset
        for (x, y, z), color in other.cells.items():
            self.cells[(x + dx, y + dy, z + dz)] = color

    def bounds(self) -> tuple[Point, Point]:
        """Lowest and highest corner of the occupied voxels, inclusive.

        Raises:
            ValueError: If the model is empty.
        """
        if not self.cells:
            raise ValueError("empty model has no bounds")
        xs, ys, zs = zip(*self.cells)
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def to_goxel_txt(self) -> str:
        """Render the model in Goxel's text format, voxels sorted by position."""
        lines = [f"{x} {y} {z} {c}\n" for (x, y, z), c in sorted(self.cells.items())]
        return GOXEL_HEADER + "".join(lines)

    def save(self, path: str | Path) -> None:
        """Write the model to a Goxel text file, creating parent folders."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_goxel_txt())

    def __len__(self) -> int:
        return len(self.cells)
