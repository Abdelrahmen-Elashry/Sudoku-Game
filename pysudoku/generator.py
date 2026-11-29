from __future__ import annotations
import random
from .board import Board
from .exceptions import InvalidDifficultyError
from .solver import Solver

# How many clues (given digits) the generator tries to leave on the board.
CLUES = {"easy": 40, "medium": 32, "hard": 26}


class Generator:
    def __init__(self, seed: int | None = None) -> None:
        """Prepare a generator. The same seed always gives the same puzzle."""
        self._rng = random.Random(seed)

    def generate(self, difficulty: str = "medium") -> Board:
        """Generate a puzzle that has exactly one solution.

        Starts from a random full solution, then removes digits one by one,
        keeping each removal only if the puzzle still has a unique solution.
        Raises InvalidDifficultyError if the difficulty is not in CLUES.
        """
        if difficulty not in CLUES:
            raise InvalidDifficultyError(
                f"Unknown difficulty {difficulty!r}, choose from {', '.join(CLUES)}"
            )

        grid = [[0] * 9 for _ in range(9)]
        self._fill(grid)

        cells = [(r, c) for r in range(9) for c in range(9)]
        self._rng.shuffle(cells)

        clues = 81
        target = CLUES[difficulty]
        for r, c in cells:
            if clues <= target:
                break
            saved = grid[r][c]
            grid[r][c] = 0
            if self._has_unique_solution(grid):
                clues -= 1
            else:
                grid[r][c] = saved  # removing it allowed 2+ solutions, put it back

        return Board.from_grid(grid)

    def _fill(self, grid: list[list[int]]) -> bool:
        """Fill the grid with a full valid solution, trying digits in random order."""
        for r in range(9):
            for c in range(9):
                if grid[r][c] == 0:
                    digits = list(range(1, 10))
                    self._rng.shuffle(digits)
                    for digit in digits:
                        if self._is_safe(grid, r, c, digit):
                            grid[r][c] = digit
                            if self._fill(grid):
                                return True
                            grid[r][c] = 0
                    return False
        return True

    @staticmethod
    def _is_safe(grid: list[list[int]], row: int, col: int, digit: int) -> bool:
        if digit in grid[row]:
            return False
        if any(grid[r][col] == digit for r in range(9)):
            return False
        box_r = row // 3 * 3
        box_c = col // 3 * 3
        return all(
            grid[r][c] != digit
            for r in range(box_r, box_r + 3)
            for c in range(box_c, box_c + 3)
        )

    @staticmethod
    def _has_unique_solution(grid: list[list[int]]) -> bool:
        return Solver(Board.from_grid(grid)).count_solutions(limit=2) == 1
