import unittest
from pysudoku.board import Board
from pysudoku.exceptions import InvalidBoardFormatError

example = (
    "53..7....\n6..195...\n.98....6.\n"
    "8...6...3\n4..8.3..1\n7...2...6\n"
    ".6....28.\n...419..5\n....8..79"
)

class TestParsing(unittest.TestCase):
    def test_dotted_parse(self):
        board = Board.from_string(example)
        self.assertEqual(board.get(0, 0), 5)
        self.assertEqual(board.get(0, 2), 0)

    def test_eight_rows_raises(self):
        eight_rows = "\n".join(example.split("\n")[:8])
        with self.assertRaises(InvalidBoardFormatError):
            Board.from_string(eight_rows)

    def test_letter_raises(self):
        bad = example.replace("53..7....", "53x.7....", 1)
        with self.assertRaises(InvalidBoardFormatError):
            Board.from_string(bad)

    def test_is_given_and_empty_cells(self):
        b = Board.from_string(example)
        self.assertTrue(b.is_given(0, 0))
        self.assertFalse(b.is_given(0, 2))
        self.assertIn((0, 2), b.empty_cells())
        self.assertNotIn((0, 0), b.empty_cells())

    def test_copy_is_independent(self):
        a = Board.from_string(example)
        b = a.copy()
        b._grid[0][2] = 9
        self.assertEqual(a.get(0, 2), 0)
        self.assertFalse(b.is_given(0, 2))

    def test_str_has_dividers(self):
        text = str(Board.from_string(example))
        self.assertEqual(len(text.splitlines()), 11)
        self.assertIn("------+-------+------", text)

    def test_row_and_box_conflicts(self):
        bad = example.replace("53..7....", "53.57....", 1)
        conflicts = Board.from_string(bad).find_conflicts()
        self.assertIn("Row 1: number 5 appears in columns 1 and 4.", conflicts)
        self.assertIn("Box 2: number 5 appears at (1, 4) and (2, 6).", conflicts)

    def test_column_conflict(self):
        # row 1 starts with 5; put another 5 at row 9, column 1
        bad = example.replace("....8..79", "5...8..79", 1)
        conflicts = Board.from_string(bad).find_conflicts()
        self.assertIn("Column 1: number 5 appears in rows 1 and 9.", conflicts)