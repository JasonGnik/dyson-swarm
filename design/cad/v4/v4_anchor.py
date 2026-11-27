"""Project the first visible hit on a named part into the composed plate.

antenna_blender.py samples face centres and raycasts the complete drawn assembly.
Using the nearest sample to a layout hint keeps labels attached as views move.
"""
from functools import lru_cache
import json
import numpy as np
from antenna_detail import WORK


@lru_cache(maxsize=12)
def visible_points(key):
    with (WORK / f'{key}_visible.json').open() as stream:
        return json.load(stream)


def anchor(view, part, hint):
    matches = [points for name, points in visible_points(view.key).items()
               if name.startswith(part)]
    if len(matches) != 1:
        raise ValueError(f'{view.key}: expected one visible group for {part!r}, found {len(matches)}')
    uv = np.array([view.xy(point) for point in matches[0]])
    return uv[np.argmin(np.sum((uv-np.asarray(hint))**2, axis=1))]
