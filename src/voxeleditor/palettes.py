"""Colour palettes: base colours by role, varied slightly per object.

A `Palette` holds a base colour for each role (primary, secondary, dark,
accent, glow). Entities take their colours from `Palette.pick(role, rng)`,
which varies the base colour a little per object, so objects drawn from one
palette differ but stay recognisably related. Each entity decides which
palettes suit it.
"""

import colorsys
import random
from dataclasses import dataclass

from voxeleditor.voxels import Color, to_hex

ROLES = ("primary", "secondary", "dark", "accent", "glow")


def vary(color: Color, rng: random.Random, amount: float) -> str:
    """Shift a colour randomly in hue, lightness and saturation.

    Args:
        color: Base colour.
        rng: Random source.
        amount: Strength, 0 for no change; 0.1 is a clear but related shade.

    Returns:
        The varied colour as `rrggbb`.
    """
    rgb = [int(to_hex(color)[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    h, l, s = colorsys.rgb_to_hls(*rgb)
    h = (h + rng.uniform(-amount, amount) * 0.25) % 1.0
    l = min(1.0, max(0.0, l + rng.uniform(-amount, amount)))
    s = min(1.0, max(0.0, s + rng.uniform(-amount, amount)))
    return to_hex(tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, l, s)))


@dataclass(frozen=True)
class Palette:
    """Base colours by role, with per-object variation.

    Attributes:
        colors: Base colour for each role in `ROLES`.
        variation: Per-object colour variation passed to `vary`.
    """

    colors: dict[str, str]
    variation: float = 0.06

    def pick(self, role: str, rng: random.Random) -> str:
        """A varied colour for one role of one object."""
        return vary(self.colors[role], rng, self.variation)


PALETTES = {
    "green": Palette(
        colors={
            "primary": "4a8a3a",
            "secondary": "2f6a2a",
            "dark": "1e3a1a",
            "accent": "a0c040",
            "glow": "c8ff60",
        },
    ),
    "orange": Palette(
        colors={
            "primary": "d07020",
            "secondary": "8a4a1a",
            "dark": "3a2a20",
            "accent": "e0b040",
            "glow": "ffd080",
        },
    ),
}
