"""Compound building: several buildings merged so that their footprints overlap.

Each part is an ordinary `Building` (or subclass) with an offset. Parts are
merged from the lowest roof to the highest, so the taller part's walls and
roof win where they overlap and the hollow insides hide the rest.

Run: `uv run python -m voxeleditor.entities.compound_building [OUT] [--seed N] [--palette P]`
"""

import random
from dataclasses import dataclass, field

from voxeleditor.cli import run_entity_cli
from voxeleditor.entities.building import Building
from voxeleditor.palettes import Palette
from voxeleditor.voxels import Point, VoxelMap

MIN_PARTS = 2
MAX_PARTS = 3


@dataclass
class CompoundBuilding:
    """A building made of overlapping parts.

    Attributes:
        parts: (building, offset) pairs; offsets are in voxels, z normally 0.
    """

    parts: list[tuple[Building, Point]] = field(default_factory=list)

    default_output = "compound_building.txt"

    def add(self, building: Building, offset: Point) -> None:
        """Add one part at an offset."""
        self.parts.append((building, offset))

    @classmethod
    def random(
        cls, seed: int = 0, palette: Palette | None = None, style: type[Building] = Building
    ) -> "CompoundBuilding":
        """Create 2-3 random parts, each overlapping an earlier one.

        Args:
            seed: Variation seed.
            palette: Palette for every part (each part varies its colours).
            style: Building class used for the parts.
        """
        rng = random.Random(seed)
        compound = cls()
        compound.add(style.random(rng.randrange(2**31), palette), (0, 0, 0))
        for _ in range(rng.randint(MIN_PARTS, MAX_PARTS) - 1):
            part = style.random(rng.randrange(2**31), palette)
            anchor, (ax, ay, _) = rng.choice(compound.parts)
            # The part's centre lands over the anchor, so the footprints overlap.
            ox = ax + rng.randint(0, anchor.width) - part.width // 2
            oy = ay + rng.randint(0, anchor.depth) - part.depth // 2
            compound.add(part, (ox, oy, 0))
        return compound

    def build(self) -> VoxelMap:
        """Merge all parts, lowest roof first."""
        model = VoxelMap()
        for building, offset in sorted(self.parts, key=lambda p: p[0].roof_top()):
            model.merge(building.build(), offset)
        return model


if __name__ == "__main__":
    run_entity_cli(
        "CompoundBuilding",
        CompoundBuilding.default_output,
        lambda seed, palette: CompoundBuilding.random(seed, palette).build(),
    )
