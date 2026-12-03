"""Scaling of maps to fit within MAX_RESOLUTION, as graphics hardware limits textures.

When MAX_RESOLUTION is set, each map is scaled by the same factor across and
down to the largest size where:

    neither side is over MAX_RESOLUTION pixels
    both sides are a multiple of 4 pixels, the block size of compressed textures
    a grid square is still a whole number of pixels, as Foundry requires

Maps are never scaled up. Dungeon Alchemist maps are a whole number of squares,
so e.g. with MAX_RESOLUTION=8192, one 30 x 20 squares at 300 px a square
(9000 x 6000) becomes 272 px a square (8160 x 5440).

Images are resized to match (see ktx.py), and the scene's dimensions, grid and
coordinates with them (see scene.py). Both work the factor out from a floor's
.json, so they agree.

Configuration is via environment variables.
"""

import os
from fractions import Fraction

MAX_RESOLUTION = int(os.environ.get("MAX_RESOLUTION", "").strip() or 0)
BLOCK = 4


def factor(width, height, grid) -> Fraction | None:
    """What a map of width x height pixels, grid to a square, is scaled by.

    1 when MAX_RESOLUTION is unset, and None when no factor meets every condition.
    """
    if not MAX_RESOLUTION:
        return Fraction(1)
    width, height, grid = map(Fraction, (width, height, grid))
    if grid.denominator != 1 or grid < 1:
        return None
    for size in range(int(grid), 0, -1):
        f = Fraction(size, int(grid))
        sides = (width * f, height * f)
        if all(s.denominator == 1 and s <= MAX_RESOLUTION and s % BLOCK == 0 for s in sides):
            return f
    return None


def pixels(value, f: Fraction):
    """value, a number of pixels, multiplied by f and rounded, as Foundry stores them whole."""
    return value if f == 1 or value is None else round(value * f)
