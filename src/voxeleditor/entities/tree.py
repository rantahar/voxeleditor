"""Leafy tree: a trunk that splits recursively into branches with leaf clumps.

The tree is grown from a skeleton of straight segments. The trunk splits
into 2, 3 or 4 branches, each of those splits again, and so on for
`branch_levels` levels; every split makes the children shorter and thinner,
turns them away from their parent and bends them a little upwards. A 2-way
split makes one main branch that carries on nearly straight and one side
branch, and the next splits of both happen across that plane, so pairs of
splits still fill the crown in 3D instead of fanning out flat. The tips
of the last level carry round leaf clumps, which together form a rounded
crown on a bare trunk (a broadleaf tree, not a conical spruce).

Trees use their own palettes (`TREE_PALETTES`, roles bark / leaves /
leaves_light), not the building palettes.

Coordinates: the trunk stands at x = y = 0 with its base at z = 0, z up.

Run: `uv run python -m voxeleditor.entities.tree [OUT] [--seed N] [--palette P]`
"""

import math
from random import Random
from dataclasses import dataclass
from typing import Any

from voxeleditor.cli import run_entity_cli
from voxeleditor.palettes import Palette
from voxeleditor.voxels import Color, VoxelMap

MIN_HEIGHT = 10
MAX_HEIGHT = 30
TRUNK_SHARE = 0.45
CHILD_LENGTH = (0.65, 0.8)
CHILD_RADIUS = 0.7
SPLIT_ANGLE = (25.0, 45.0)
SPLIT_WAYS = (2, 3, 4)
SPLIT_WEIGHTS = (0.4, 0.4, 0.2)
MAIN_ANGLE = (8.0, 18.0)
MAIN_LENGTH = (0.8, 0.9)
UPWARD_BIAS = 0.3
LEAF_EDGE_HOLES = 0.35

TREE_PALETTES = {
    "summer": Palette(
        colors={"bark": "8a5a3a", "leaves": "4ab040", "leaves_light": "8ad850"},
    ),
    "autumn": Palette(
        colors={"bark": "7a4a30", "leaves": "e06a2a", "leaves_light": "ffb040"},
    ),
}

Vec = tuple[float, float, float]


def _norm(v: Vec) -> Vec:
    length = math.sqrt(sum(c * c for c in v)) or 1.0
    return (v[0] / length, v[1] / length, v[2] / length)


def _cross(a: Vec, b: Vec) -> Vec:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _perpendicular(d: Vec, hint: Vec | None = None) -> tuple[Vec, Vec]:
    """Two unit vectors perpendicular to `d` and to each other.

    Args:
        d: Unit direction.
        hint: If given and not parallel to `d`, the first vector is the part
            of `hint` perpendicular to `d`.
    """
    if hint is not None and abs(sum(a * b for a, b in zip(d, _norm(hint)))) < 0.95:
        w = _norm(_cross(d, hint))
        return _cross(w, d), w
    helper = (1.0, 0.0, 0.0) if abs(d[2]) > 0.9 else (0.0, 0.0, 1.0)
    u = _norm(_cross(d, helper))
    return u, _cross(d, u)


@dataclass(frozen=True)
class Segment:
    """One straight piece of the skeleton.

    Attributes:
        start: Start point.
        end: End point.
        radius: Wood radius in voxels.
        level: 0 for the trunk, +1 per split.
    """

    start: Vec
    end: Vec
    radius: float
    level: int


@dataclass
class Tree:
    """A leafy tree grown by a simple recursive branching rule.

    Attributes:
        height: Rough overall height in voxels; sets trunk length and thickness.
        branch_levels: Number of splits from trunk to the leafy tips.
        shape_seed: Seed for the branching angles and lengths.
    """

    height: int = 18
    branch_levels: int = 3
    shape_seed: int = 0
    bark_color: Color = "8a5a3a"
    leaf_color: Color = "4ab040"
    leaf_light_color: Color = "8ad850"

    default_output = "tree.txt"

    @classmethod
    def random_params(cls, rng: Random) -> dict[str, Any]:
        """Random size; smaller trees get fewer branch levels on average."""
        height = rng.randint(MIN_HEIGHT, MAX_HEIGHT)
        levels = round(1 + height / 8 + rng.uniform(-0.6, 0.6))
        return {
            "height": height,
            "branch_levels": min(4, max(2, levels)),
            "shape_seed": rng.randrange(2**31),
        }

    @classmethod
    def palette_colors(cls, palette: Palette, rng: Random) -> dict[str, Color]:
        """Map tree palette roles to this class's colour parameters."""
        return {
            "bark_color": palette.pick("bark", rng),
            "leaf_color": palette.pick("leaves", rng),
            "leaf_light_color": palette.pick("leaves_light", rng),
        }

    @classmethod
    def random(cls, seed: int = 0, palette: Palette | None = None) -> "Tree":
        """Create a randomly varied tree; the same seed gives the same one.

        Args:
            seed: Variation seed.
            palette: Tree palette; defaults to `TREE_PALETTES["summer"]`.
        """
        rng = Random(seed)
        params = cls.random_params(rng)
        params.update(cls.palette_colors(palette or TREE_PALETTES["summer"], rng))
        return cls(**params)

    def skeleton(self) -> list[Segment]:
        """The branch segments, trunk first; the same shape seed gives the same ones."""
        rng = Random(self.shape_seed)
        segments: list[Segment] = []
        trunk_dir = _norm((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 1.0))
        radius = max(1.0, self.height / 12)
        self._grow(rng, (0.0, 0.0, 0.0), trunk_dir, self.height * TRUNK_SHARE, radius, 0, segments)
        return segments

    def _grow(
        self,
        rng: Random,
        start: Vec,
        direction: Vec,
        length: float,
        radius: float,
        level: int,
        out: list[Segment],
        across: Vec | None = None,
    ) -> None:
        """Add one segment and, below the last level, its child branches.

        Args:
            across: Normal of the 2-way split this segment came from; the
                next split then happens in a plane across it.
        """
        end = tuple(s + d * length for s, d in zip(start, direction))
        out.append(Segment(start, end, radius, level))
        if level == self.branch_levels:
            return
        u, w = _perpendicular(direction, across)
        children = rng.choices(SPLIT_WAYS, SPLIT_WEIGHTS)[0]
        azimuth0 = rng.uniform(-0.3, 0.3) if across else rng.uniform(0, 2 * math.pi)
        child_radius = max(0.5, radius * CHILD_RADIUS)
        for i in range(children):
            azimuth = azimuth0 + 2 * math.pi * i / children + rng.uniform(-0.4, 0.4)
            main = children == 2 and i == 0
            tilt = math.radians(rng.uniform(*(MAIN_ANGLE if main else SPLIT_ANGLE)))
            side = tuple(math.cos(azimuth) * a + math.sin(azimuth) * b for a, b in zip(u, w))
            child = tuple(math.cos(tilt) * d + math.sin(tilt) * s for d, s in zip(direction, side))
            child = _norm((child[0], child[1], child[2] + UPWARD_BIAS))
            child_length = length * rng.uniform(*(MAIN_LENGTH if main else CHILD_LENGTH))
            normal = _cross(direction, side) if children == 2 else None
            self._grow(rng, end, child, child_length, child_radius, level + 1, out, normal)

    def tips(self) -> list[Vec]:
        """End points of the last-level branches, where the leaf clumps sit."""
        return [s.end for s in self.skeleton() if s.level == self.branch_levels]

    def build(self) -> VoxelMap:
        """Build the model: leaf clumps first, then wood, so branches show through."""
        model = VoxelMap()
        segments = self.skeleton()
        leaf_rng = Random(self.shape_seed + 1)
        for seg in segments:
            if seg.level == self.branch_levels:
                length = math.dist(seg.start, seg.end)
                self.add_leaf_clump(model, seg.end, max(2.0, length * 0.9), leaf_rng)
        for seg in segments:
            self.add_wood(model, seg)
        return model

    def add_wood(self, model: VoxelMap, seg: Segment) -> None:
        """Fill a segment as a chain of balls of its radius in the bark colour."""
        steps = max(1, math.ceil(math.dist(seg.start, seg.end) * 2))
        r = int(math.ceil(seg.radius))
        for i in range(steps + 1):
            t = i / steps
            cx, cy, cz = (a + (b - a) * t for a, b in zip(seg.start, seg.end))
            px, py, pz = round(cx), round(cy), round(cz)
            for x in range(px - r, px + r + 1):
                for y in range(py - r, py + r + 1):
                    for z in range(max(0, pz - r), pz + r + 1):
                        if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= seg.radius**2 + 0.25:
                            model.set(x, y, z, self.bark_color)

    def add_leaf_clump(
        self, model: VoxelMap, center: Vec, radius: float, rng: Random
    ) -> None:
        """Add a roughly round clump of leaves, lighter on its upper half.

        Args:
            model: Model to add to.
            center: Clump centre.
            radius: Clump radius in voxels.
            rng: Random source for the ragged edge.
        """
        cx, cy, cz = center
        r = int(math.ceil(radius))
        for x in range(round(cx) - r, round(cx) + r + 1):
            for y in range(round(cy) - r, round(cy) + r + 1):
                for z in range(max(1, round(cz) - r), round(cz) + r + 1):
                    d = math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
                    if d > radius or (d > radius - 1 and rng.random() < LEAF_EDGE_HOLES):
                        continue
                    color = self.leaf_light_color if z > cz + radius / 3 else self.leaf_color
                    model.set(x, y, z, color)

    @classmethod
    def main(cls) -> None:
        """Command line: build a random tree and save it."""
        run_entity_cli(
            cls.__name__,
            cls.default_output,
            lambda seed, p: cls.random(seed, p).build(),
            palettes=TREE_PALETTES,
        )


if __name__ == "__main__":
    Tree.main()
