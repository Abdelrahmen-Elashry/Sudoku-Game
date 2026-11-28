from __future__ import annotations
from .board import Board
from .exceptions import InvalidBoardError

class Solver:
    def __init__(self, board: Board) -> None:
        """Prepare a solver for a board.

        Raises InvalidBoardError if the starting board has conflicts.
        The given board is never modified; the search runs on a copy.
        """
        conflicts = board.find_conflicts()
        if conflicts:
            raise InvalidBoardError("\n".join(conflicts))
        self._board = board
        self._grid = board.grid

    def _is_safe(self, row: int, col: int, digit: int) -> bool:
        # Row
        if digit in self._grid[row]:
            return False

        # Column
        for r in range(9):
            if self._grid[r][col] == digit:
                return False

        # Box (0, 3, 6)
        box_r = row // 3 * 3
        box_c = col // 3 * 3
        for r in range(box_r, box_r + 3):
            for c in range(box_c, box_c + 3):
                if self._grid[r][c] == digit:
                    return False

        return True

    def _find_empty(self) -> tuple[int, int] | None:
        for r in range(9):
            for c in range(9):
                if self._grid[r][c] == 0:
                    return (r, c)
        return None

    def _backtrack(self) -> bool:
        cell = self._find_empty()
        if cell is None:     # Base Case -> Done!
            return True

        row, col = cell
        for digit in range(1, 10):
            if self._is_safe(row, col, digit):
                self._grid[row][col] = digit     # Try
                if self._backtrack():
                    return True
                self._grid[row][col] = 0         # Undo

        return False     # No number is valid

    def solve(self) -> Board | None:
        """Solve the puzzle with backtracking.

        Returns a new solved Board, or None if no solution exists.
        """
        self._grid = self._board.grid
        if self._backtrack():
            return Board.from_grid(self._grid)
        return None

    def _count(self, limit: int) -> int:
        cell = self._find_empty()
        if cell is None:
            return 1

        row, col = cell
        found = 0
        for digit in range(1, 10):
            if self._is_safe(row, col, digit):
                self._grid[row][col] = digit
                found += self._count(limit - found)
                self._grid[row][col] = 0
                if found >= limit:
                    break
        return found

    def count_solutions(self, limit: int = 2) -> int:
        """Count solutions, stopping as soon as `limit` have been found.

        Returns 0 (no solution), 1 (unique) or `limit` (at least that many).
        """
        self._grid = self._board.grid
        return self._count(limit)