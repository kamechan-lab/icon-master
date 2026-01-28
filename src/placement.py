from __future__ import annotations

from typing import Optional

from .models import UsageList, PlacementList, PlacementItem
from .placement_strategy import PlacementPriorityStrategy, TapEaseV1Strategy


def usage_to_placement(
    usage: UsageList,
    rows: int,
    cols: int,
    max_apps: Optional[int] = None,
    strategy: Optional[PlacementPriorityStrategy] = None,
) -> PlacementList:
    """
    Map : usage ranking -> placement (row,col) using a swappable strategy.

    - strategy defines which cells are "better" (priority order).
    - usage rank order fills those cells from best to worst.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError("rows and cols must be >= 1")

    strategy = strategy or TapEaseV1Strategy()

    # Sort apps by usage rank (1 is most-used)
    apps = sorted(usage.items, key=lambda x: x.rank)
    capacity = rows * cols
    limit = min(len(apps), capacity)
    if max_apps is not None:
        limit = min(limit, max_apps)

    coords = strategy.priority_coords(rows, cols)  # best-first
    coords = coords[:limit]

    items = []
    for i in range(limit):
        items.append(PlacementItem(app_name=apps[i].app_name, row=coords[i][0], col=coords[i][1]))

    return PlacementList(items=items)


def build_rank_matrix(
    rows: int,
    cols: int,
    strategy: Optional[PlacementPriorityStrategy] = None,
) -> list[list[int]]:
    """
    Utility: generate the placement ranking matrix (1 best).
    """
    strategy = strategy or TapEaseV1Strategy()
    return strategy.rank_matrix(rows, cols)
