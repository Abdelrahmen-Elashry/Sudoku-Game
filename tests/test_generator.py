import unittest
from pysudoku.board import Board
from pysudoku.exceptions import InvalidDifficultyError
from pysudoku.generator import CLUES, Generator
from pysudoku.solver import Solver


def clue_count(board: Board) -> int:
    return 81 - len(board.empty_cells())


class TestGeneratorPuzzle(unittest.TestCase):
    def test_puzzle_has_exactly_one_solution(self) -> None:
        for level in CLUES:
            with self.subTest(level=level):
                board = Generator(seed=1).generate(level)
                self.assertEqual(Solver(board).count_solutions(), 1)

    def test_puzzle_has_no_conflicts(self) -> None:
        board = Generator(seed=2).generate("medium")
        self.assertEqual(board.find_conflicts(), [])

    def test_puzzle_can_be_solved(self) -> None:
        board = Generator(seed=5).generate("medium")
        self.assertIsNotNone(Solver(board).solve())

    def test_default_difficulty_is_medium(self) -> None:
        board = Generator(seed=6).generate()
        self.assertGreaterEqual(clue_count(board), CLUES["medium"])

    def test_clue_count_reaches_the_target(self) -> None:
        for level, target in CLUES.items():
            with self.subTest(level=level):
                board = Generator(seed=3).generate(level)
                self.assertGreaterEqual(clue_count(board), target)

    def test_harder_level_has_fewer_clues(self) -> None:
        easy = Generator(seed=4).generate("easy")
        hard = Generator(seed=4).generate("hard")
        self.assertGreater(clue_count(easy), clue_count(hard))


class TestGeneratorSeed(unittest.TestCase):
    def test_same_seed_gives_same_puzzle(self) -> None:
        first = Generator(seed=7).generate("easy")
        second = Generator(seed=7).generate("easy")
        self.assertEqual(first.grid, second.grid)

    def test_different_seed_gives_different_puzzle(self) -> None:
        first = Generator(seed=7).generate("easy")
        second = Generator(seed=8).generate("easy")
        self.assertNotEqual(first.grid, second.grid)


class TestGeneratorErrors(unittest.TestCase):
    def test_unknown_difficulty_is_refused(self) -> None:
        with self.assertRaises(InvalidDifficultyError):
            Generator(seed=1).generate("extreme")


if __name__ == "__main__":
    unittest.main()
