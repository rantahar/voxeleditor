"""Building base: a rectangular, multi-floor building that subclasses restyle.

`Building` is the base for every building entity. It holds the parameters
(size, floors, colours) and builds the model in fixed steps: walls, floor
slabs, windows, door, roof, chimney. A new building style subclasses it and
overrides only what differs: colour defaults, `random_params` for its
variation, or single `add_*` steps (see `bot_building.py`).

Coordinates: x along the front, y into the depth, z up; the front wall is
at y = 0 and the ground floor slab at z = 0.

Run: `uv run python -m voxeleditor.entities.building [OUT] [--seed N] [--palette P]`
"""

import random
from dataclasses import dataclass
from typing import Any

from voxeleditor.cli import run_entity_cli
from voxeleditor.palettes import Palette
from voxeleditor.voxels import Color, VoxelMap

WALL_COLORS = ["d8c8a8", "e8e0d0", "c09070", "a8b0b8", "f0d8a0"]
ROOF_COLORS = ["a03020", "6a3a2a", "505860", "7a5030"]
WALLS = ("front", "back", "left", "right")


@dataclass
class Building:
    """A rectangular building with windows, a door, a gable roof and a chimney.

    Attributes:
        width: Size along x (the front wall), in voxels.
        depth: Size along y, in voxels.
        floors: Number of floors.
        floor_height: Height of one floor including its slab.
        window_spacing: Distance between window starts along a wall.
        chimney: Whether to add a chimney.
    """

    width: int = 12
    depth: int = 10
    floors: int = 2
    floor_height: int = 5
    window_spacing: int = 4
    chimney: bool = True
    wall_color: Color = "d8c8a8"
    trim_color: Color = "8a6a4a"
    window_color: Color = "7ab8e0"
    door_color: Color = "6a4020"
    roof_color: Color = "a03020"
    chimney_color: Color = "707070"

    default_output = "building.txt"

    @property
    def height(self) -> int:
        """Height of the walls, without the roof."""
        return self.floors * self.floor_height

    @classmethod
    def random_params(cls, rng: random.Random) -> dict[str, Any]:
        """Pick varied constructor parameters; subclasses extend or replace this."""
        return {
            "width": rng.randint(8, 16),
            "depth": rng.randint(8, 14),
            "floors": rng.randint(1, 3),
            "chimney": rng.random() < 0.6,
            "wall_color": rng.choice(WALL_COLORS),
            "roof_color": rng.choice(ROOF_COLORS),
        }

    @classmethod
    def palette_colors(cls, palette: Palette, rng: random.Random) -> dict[str, Color]:
        """Map palette colour roles to this class's colour parameters."""
        return {
            "wall_color": palette.pick("primary", rng),
            "roof_color": palette.pick("secondary", rng),
            "trim_color": palette.pick("dark", rng),
            "chimney_color": palette.pick("dark", rng),
            "door_color": palette.pick("accent", rng),
            "window_color": palette.pick("glow", rng),
        }

    @classmethod
    def random(cls, seed: int = 0, palette: Palette | None = None) -> "Building":
        """Create a randomly varied building; the same seed gives the same one.

        Args:
            seed: Variation seed.
            palette: If given, colours come from the palette, varied per building.
        """
        rng = random.Random(seed)
        params = cls.random_params(rng)
        if palette is not None:
            params.update(cls.palette_colors(palette, rng))
        return cls(**params)

    def build(self) -> VoxelMap:
        """Build the model by running every construction step in order."""
        model = VoxelMap()
        self.add_walls(model)
        self.add_floor_slabs(model)
        self.add_windows(model)
        self.add_door(model)
        self.add_roof(model)
        if self.chimney:
            self.add_chimney(model)
        return model

    def wall_length(self, wall: str) -> int:
        """Length of a wall along its own direction."""
        return self.width if wall in ("front", "back") else self.depth

    def paint_wall(
        self, model: VoxelMap, wall: str, a0: int, a1: int, z0: int, z1: int, color: Color
    ) -> None:
        """Fill a rectangle on one outer wall.

        Args:
            model: Model to paint into.
            wall: One of "front" (y = 0), "back", "left" (x = 0) or "right".
            a0: Start position along the wall, inclusive.
            a1: End position along the wall, inclusive.
            z0: Bottom height, inclusive.
            z1: Top height, inclusive.
            color: Fill colour.
        """
        x_max, y_max = self.width - 1, self.depth - 1
        boxes = {
            "front": ((a0, 0, z0), (a1, 0, z1)),
            "back": ((a0, y_max, z0), (a1, y_max, z1)),
            "left": ((0, a0, z0), (0, a1, z1)),
            "right": ((x_max, a0, z0), (x_max, a1, z1)),
        }
        model.fill_box(*boxes[wall], color)

    def door_span(self) -> tuple[int, int]:
        """Start and end x of the door on the front wall, inclusive."""
        start = self.width // 2 - 1
        return start, start + 1

    def add_walls(self, model: VoxelMap) -> None:
        """Add the four outer walls, with corner posts in the trim colour."""
        top = self.height - 1
        for wall in WALLS:
            self.paint_wall(model, wall, 0, self.wall_length(wall) - 1, 0, top, self.wall_color)
        for x in (0, self.width - 1):
            for y in (0, self.depth - 1):
                model.fill_box((x, y, 0), (x, y, top), self.trim_color)

    def add_floor_slabs(self, model: VoxelMap) -> None:
        """Add a floor slab at the base of every floor; it shows as a band outside."""
        for floor in range(self.floors):
            z = floor * self.floor_height
            model.fill_box((0, 0, z), (self.width - 1, self.depth - 1, z), self.trim_color)

    def window_starts(self, wall: str) -> list[int]:
        """Start positions of 2-wide windows along a wall, centred on it."""
        length = self.wall_length(wall)
        count = max(0, (length - 6) // self.window_spacing + 1)
        span = (count - 1) * self.window_spacing + 2
        first = (length - span) // 2
        return [first + i * self.window_spacing for i in range(count)]

    def add_windows(self, model: VoxelMap) -> None:
        """Add 2x2 windows on every wall and floor, except where the door is."""
        door0, door1 = self.door_span()
        for floor in range(self.floors):
            z = floor * self.floor_height + 2
            for wall in WALLS:
                for a in self.window_starts(wall):
                    blocked = floor == 0 and wall == "front" and a <= door1 and a + 1 >= door0
                    if not blocked:
                        self.paint_wall(model, wall, a, a + 1, z, z + 1, self.window_color)

    def add_door(self, model: VoxelMap) -> None:
        """Add a door, 2 wide and 3 high, in the middle of the front wall."""
        door0, door1 = self.door_span()
        self.paint_wall(model, "front", door0, door1, 1, 3, self.door_color)

    def roof_top(self) -> int:
        """Height of the highest roof layer."""
        return self.height + (self.depth + 1) // 2 - 1

    def add_roof(self, model: VoxelMap) -> None:
        """Add a gable roof sloping down to the front and back walls."""
        for i in range((self.depth + 1) // 2):
            z = self.height + i
            for y in (i, self.depth - 1 - i):
                model.fill_box((0, y, z), (self.width - 1, y, z), self.roof_color)
            if i + 1 <= self.depth - 2 - i:
                for x in (0, self.width - 1):
                    model.fill_box((x, i + 1, z), (x, self.depth - 2 - i, z), self.wall_color)

    def add_chimney(self, model: VoxelMap) -> None:
        """Add a 2x2 chimney through the back slope, rising above the ridge."""
        x, y = self.width - 3, self.depth - 3
        model.fill_box((x, y, self.height), (x + 1, y + 1, self.roof_top() + 2), self.chimney_color)

    @classmethod
    def main(cls) -> None:
        """Command line: build a random variant of this class and save it."""
        run_entity_cli(
            cls.__name__, cls.default_output, lambda seed, f: cls.random(seed, f).build()
        )


if __name__ == "__main__":
    Building.main()
