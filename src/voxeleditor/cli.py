"""Command line shared by entity scripts: output path, seed and palette."""

import argparse
import random
from collections.abc import Callable

from voxeleditor.palettes import PALETTES, Palette
from voxeleditor.voxels import OUTPUT_DIR, VoxelMap


def run_entity_cli(
    name: str,
    default_output: str,
    make: Callable[[int, Palette | None], VoxelMap],
    palettes: dict[str, Palette] = PALETTES,
) -> None:
    """Parse `[OUT] [--seed N] [--palette NAME]`, build the model and save it.

    Args:
        name: Entity name shown in the help text.
        default_output: File name inside `OUTPUT_DIR` used when OUT is omitted.
        make: Builds the model from a seed and an optional palette.
        palettes: Palettes this entity accepts; the building palettes by default.
    """
    parser = argparse.ArgumentParser(description=f"Build a random {name}.")
    parser.add_argument("output", nargs="?", default=OUTPUT_DIR / default_output)
    parser.add_argument("--seed", type=int, help="variation seed (random if omitted)")
    parser.add_argument("--palette", choices=sorted(palettes), help="colour palette")
    args = parser.parse_args()
    seed = args.seed if args.seed is not None else random.randrange(2**31)
    palette = palettes[args.palette] if args.palette else None
    make(seed, palette).save(args.output)
    print(f"wrote {args.output} (seed {seed})")
