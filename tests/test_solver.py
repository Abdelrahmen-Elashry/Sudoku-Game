import unittest
import time
from pysudoku.board import Board
from pysudoku.exceptions import InvalidBoardError
from pysudoku.solver import Solver

PUZZLE = """\
53..7....
6..195...
.98....6.
8...6...3
4..8.3..1
7...2...6
.6....28.
...419..5
....8..79
"""

EXPECTED = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]

BAD_PUZZLE = PUZZLE.replace("53..7....", "53.57....", 1)


class TestSolverSafety(unittest.TestCase):
    def setUp(self) -> None:
        self.board = Board.from_string(PUZZLE)
        self.solver = Solver(self.board)

    def test_unsafe_when_digit_in_row(self) -> None:
        self.assertFalse(self.solver._is_safe(0, 2, 7))

    def test_unsafe_when_digit_in_column(self) -> None:
        self.assertFalse(self.solver._is_safe(4, 1, 9))

    def test_unsafe_when_digit_in_box(self) -> None:
        self.assertFalse(self.solver._is_safe(0, 2, 6))

    def test_safe_when_digit_is_free(self) -> None:
        self.assertTrue(self.solver._is_safe(0, 2, 4))

    def test_invalid_board_is_refused(self) -> None:
        with self.assertRaises(InvalidBoardError):
            Solver(Board.from_string(BAD_PUZZLE))

    def test_scratch_grid_is_independent(self) -> None:
        self.solver._grid[0][2] = 9
        self.assertEqual(self.board.get(0, 2), 0)


class TestSolverSolve(unittest.TestCase):
    def setUp(self) -> None:
        self.board = Board.from_string(PUZZLE)
        self.solver = Solver(self.board)

    def test_solves_sample_puzzle(self) -> None:
        solved = self.solver.solve()
        self.assertIsNotNone(solved)
        self.assertEqual(solved.grid, EXPECTED)

    def test_original_board_unchanged(self) -> None:
        before = len(self.board.empty_cells())
        self.solver.solve()
        self.assertEqual(len(self.board.empty_cells()), before)
        self.assertGreater(before, 0)

    def test_solve_twice_gives_same_result(self) -> None:
        first = self.solver.solve()
        second = self.solver.solve()
        self.assertEqual(first.grid, second.grid)

class TestSolverCount(unittest.TestCase):
    def test_sample_is_unique(self) -> None:
        solver = Solver(Board.from_string(PUZZLE))
        self.assertEqual(solver.count_solutions(), 1)

    def test_multiple_solutions(self) -> None:
        text = PUZZLE.replace("53..7....", "....7....", 1)
        solver = Solver(Board.from_string(text))
        self.assertEqual(solver.count_solutions(), 2)

    def test_no_solution(self) -> None:
        rows = ["123456780", "........9"] + ["........."] * 7
        board = Board.from_string("\n".join(rows))
        self.assertEqual(board.find_conflicts(), [])
        self.assertEqual(Solver(board).count_solutions(), 0)

    def test_empty_board_is_fast(self) -> None:
        board = Board.from_string("\n".join(["0" * 9] * 9))
        start = time.perf_counter()
        self.assertEqual(Solver(board).count_solutions(), 2)
        self.assertLess(time.perf_counter() - start, 1.0)

    def test_limit_one_stops_at_one(self) -> None:
        text = PUZZLE.replace("53..7....", "....7....", 1)
        self.assertEqual(Solver(Board.from_string(text)).count_solutions(limit=1), 1)

    def test_count_leaves_board_untouched(self) -> None:
        board = Board.from_string(PUZZLE)
        before = len(board.empty_cells())
        Solver(board).count_solutions()
        self.assertEqual(len(board.empty_cells()), before)

if __name__ == "__main__":
    unittest.main()