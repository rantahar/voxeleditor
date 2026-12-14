"""Bot building: a futuristic `Building` with glowing window bands and an antenna.

Shows how a building style is made: subclass `Building`, change the colour
defaults, extend `random_params`, and override single construction steps.

Run: `uv run python -m voxeleditor.entities.bot_building [OUT] [--seed N] [--palette P]`
"""

import random
from dataclasses import dataclass
from typing import Any

from voxeleditor.entities.building import WALLS, Building
from voxeleditor.palettes import Palette
from voxeleditor.voxels import Color, VoxelMap

GLOW_COLORS = ["40f0ff", "60ff80", "ff60d0", "ffc030"]
METAL_COLORS = ["7a8aa8", "90a0c0", "5a6a90", "a8b8d0"]


@dataclass
class BotBuilding(Building):
    """A metal building with full-length window bands, a flat roof and an antenna."""

    chimney: bool = False
    floor_height: int = 4
    wall_color: Color = "7a8aa8"
    trim_color: Color = "3a4468"
    window_color: Color = "40f0ff"
    door_color: Color = "ffc030"
    roof_color: Color = "4a5478"
    antenna_color: Color = "e0e8f0"
    beacon_color: Color = "ff4040"

    default_output = "bot_building.txt"

    @classmethod
    def random_params(cls, rng: random.Random) -> dict[str, Any]:
        """Taller and metallic: base variation plus glow and metal colours."""
        params = super().random_params(rng)
        params.update(
            floors=rng.randint(2, 5),
            chimney=False,
            wall_color=rng.choice(METAL_COLORS),
            window_color=rng.choice(GLOW_COLORS),
            roof_color="4a5478",
        )
        return params

    @classmethod
    def palette_colors(cls, palette: Palette, rng: random.Random) -> dict[str, Color]:
        """Base mapping plus the antenna (accent) and beacon (glow)."""
        colors = super().palette_colors(palette, rng)
        colors.update(antenna_color=palette.pick("accent", rng), beacon_color=palette.pick("glow", rng))
        return colors

    def add_windows(self, model: VoxelMap) -> None:
        """Add a one-voxel glowing band around each floor, between the corners."""
        for floor in range(self.floors):
            z = floor * self.floor_height + 2
            for wall in WALLS:
                self.paint_wall(model, wall, 1, self.wall_length(wall) - 2, z, z, self.window_color)

    def roof_top(self) -> int:
        """Height of the flat roof slab."""
        return self.height

    def add_roof(self, model: VoxelMap) -> None:
        """Add a flat roof and an antenna mast with a beacon in the middle."""
        top = self.roof_top()
        model.fill_box((0, 0, top), (self.width - 1, self.depth - 1, top), self.roof_color)
        x, y = self.width // 2, self.depth // 2
        model.fill_box((x, y, top + 1), (x, y, top + 4), self.antenna_color)
        model.set(x, y, top + 5, self.beacon_color)


if __name__ == "__main__":
    BotBuilding.main()
