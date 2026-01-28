from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Tuple


Coord = Tuple[int, int]  # (row, col)


class PlacementPriorityStrategy(ABC):
    """
    Returns coordinates in priority order (best tappable first).
    rank=1 corresponds to coords[0].
    """

    @abstractmethod
    def priority_coords(self, rows: int, cols: int) -> List[Coord]:
        raise NotImplementedError

    def rank_matrix(self, rows: int, cols: int) -> List[List[int]]:
        """
        Build a matrix where each cell holds its priority rank (1 is best).
        """
        coords = self.priority_coords(rows, cols)
        mat = [[0 for _ in range(cols)] for _ in range(rows)]
        for i, (r, c) in enumerate(coords, start=1):
            mat[r][c] = i
        return mat


@dataclass(frozen=True)
class TapEaseV1Strategy(PlacementPriorityStrategy):
    """
    Implements your rules:

    1) Bottom 2 rows x right 2 cols are:
       [[3, 1],
        [2, 4]]
       where first row is (rows-2), second row is (rows-1),
       and columns are (cols-2), (cols-1)

    2) Bottom 2 rows, columns from "right 3rd and leftwards":
       top(bottom-1): 5,7,9,... (going left)
       bottom:        6,8,10,... (going left)
       i.e. for offset_from_right = 3..cols:
         top rank = 2*(offset-3)+5
         bottom rank = top+1
       (We generate by priority order so rank numbers follow automatically.)

    3) From the 3rd row from bottom and above:
       rows are processed from bottom to top (lower rows are easier to tap),
       and within each row, right to left (right is easier than left).
       Ranking continues after rule (1)(2).
    """

    def priority_coords(self, rows: int, cols: int) -> List[Coord]:
        if rows <= 0 or cols <= 0:
            raise ValueError("rows and cols must be >= 1")

        coords: List[Coord] = []

        # --- Rule set for bottom two rows, if exist ---
        if rows >= 2:
            r_top = rows - 2
            r_bot = rows - 1

            # (1) bottom2 x right2 template [[3,1],[2,4]]
            if cols >= 2:
                c_left = cols - 2
                c_right = cols - 1
                # rank order: 1,2,3,4 -> coords in that order
                # 1 at (r_top, c_right), 2 at (r_bot, c_left),
                # 3 at (r_top, c_left), 4 at (r_bot, c_right)
                coords.extend([
                    (r_top, c_right),
                    (r_bot, c_left),
                    (r_top, c_left),
                    (r_bot, c_right),
                ])
            else:
                # cols == 1: only one column exists; define simplest: top then bottom
                coords.extend([(r_top, 0), (r_bot, 0)])

            # (2) bottom2 rows, from right 3rd col to leftwards
            # We add cells in increasing rank order:
            # offset=3 => (r_top, cols-3) then (r_bot, cols-3)
            # offset=4 => (r_top, cols-4) then (r_bot, cols-4) ...
            if cols >= 3:
                for offset in range(3, cols + 1):
                    c = cols - offset
                    coords.append((r_top, c))
                    coords.append((r_bot, c))

            # (3) rows above bottom2: from rows-3 down to 0
            for r in range(rows - 3, -1, -1):
                for c in range(cols - 1, -1, -1):
                    coords.append((r, c))

        else:
            # rows == 1: only one row; right to left
            for c in range(cols - 1, -1, -1):
                coords.append((0, c))

        # Sanity: ensure all cells included exactly once
        # (kept minimal; can be removed for perf)
        if len(coords) != rows * cols:
            # In case of duplicates due to weird edge handling, fix robustly:
            seen = set()
            unique: List[Coord] = []
            for xy in coords:
                if xy not in seen:
                    seen.add(xy)
                    unique.append(xy)
            # add any missing
            for r in range(rows):
                for c in range(cols):
                    if (r, c) not in seen:
                        unique.append((r, c))
            coords = unique

        return coords
