import unittest

from pysudoku.board import Board
from pysudoku.verifier import Verifier

PUZZLE = """
530070000
600195000
098000060
800060003
400803001
700020006
060000280
000419005
000080079
"""

SOLUTION = [
    "534678912",
    "672195348",
    "198342567",
    "859761423",
    "426853791",
    "713924856",
    "961537284",
    "287419635",
    "345286179",
]

SUBMISSION_SAMPLE = [
    "534678912",
    "678195348",
    "198342567",
    "859761423",
    "426853791",
    "713924856",
    "961537284",
    "287419635",
    "045286179",
]


def verify(rows: list[str]):
    puzzle = Board.from_string(PUZZLE)
    submission = Board.from_string("\n".join(rows))
    return Verifier(puzzle, submission).verify()


class TestVerifier(unittest.TestCase):
    def test_case_9_sample_submission(self):
        report = verify(SUBMISSION_SAMPLE)
        self.assertEqual(report.status, "INVALID SOLUTION")
        self.assertEqual(len(report.problems), 4)
        self.assertEqual(report.problems[0], "Row 9, Column 1: cell is empty.")

    def test_case_10_correct_solution(self):
        report = verify(SOLUTION)
        self.assertEqual(report.status, "VALID SOLUTION")
        self.assertEqual(report.problems, [])

    def test_case_11_one_empty_cell(self):
        rows = SOLUTION.copy()
        rows[8] = "045286179"
        report = verify(rows)
        self.assertEqual(report.status, "INCOMPLETE")
        self.assertEqual(report.problems, ["Row 9, Column 1: cell is empty."])

    def test_case_12_changed_given(self):
        rows = SOLUTION.copy()
        rows[0] = "334678912"
        report = verify(rows)
        self.assertEqual(report.status, "INVALID SOLUTION")
        self.assertEqual(
            report.problems[0],
            "Row 1, Column 1: value 3 overwrites the given number 5.",
        )


if __name__ == "__main__":
    unittest.main()