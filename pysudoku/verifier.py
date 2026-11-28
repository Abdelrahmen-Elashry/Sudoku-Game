from dataclasses import dataclass, field

from pysudoku.board import Board


@dataclass
class VerificationReport:
    """Result of grading a submission: a status and the list of problems."""
    status: str
    problems: list[str] = field(default_factory=list)


class Verifier:
    def __init__(self, puzzle: Board, submission: Board) -> None:
        """Store the original puzzle and the player's submission to compare."""
        self._puzzle = puzzle
        self._submission = submission

    def _changed_givens(self) -> list[str]:
        problems = []
        for r in range(9):
            for c in range(9):
                if self._puzzle.is_given(r, c):
                    given = self._puzzle.get(r, c)
                    value = self._submission.get(r, c)
                    if value != given:
                        problems.append(
                            f"Row {r + 1}, Column {c + 1}: value {value} "
                            f"overwrites the given number {given}."
                        )
        return problems

    def _empty_cells(self) -> list[str]:
        return [
            f"Row {r + 1}, Column {c + 1}: cell is empty."
            for r in range(9)
            for c in range(9)
            if self._submission.get(r, c) == 0
        ]

    @staticmethod
    def _duplicates(cells: list[tuple[int, int]], grid: list[list[int]]) -> dict[int, list[tuple[int, int]]]:
        seen: dict[int, list[tuple[int, int]]] = {}
        for r, c in cells:
            digit = grid[r][c]
            if digit != 0:
                seen.setdefault(digit, []).append((r, c))
        return {d: pos for d, pos in seen.items() if len(pos) > 1}

    def _duplicate_problems(self) -> list[str]:
        grid = self._submission.grid
        problems = []

        for r in range(9):
            cells = [(r, c) for c in range(9)]
            for digit, pos in self._duplicates(cells, grid).items():
                cols = " and ".join(str(c + 1) for _, c in pos)
                problems.append(f"Row {r + 1}: number {digit} appears in columns {cols}.")

        for c in range(9):
            cells = [(r, c) for r in range(9)]
            for digit, pos in self._duplicates(cells, grid).items():
                rows = " and ".join(str(r + 1) for r, _ in pos)
                problems.append(f"Column {c + 1}: number {digit} appears in rows {rows}.")

        for b in range(9):
            br, bc = b // 3 * 3, b % 3 * 3
            cells = [(br + i, bc + j) for i in range(3) for j in range(3)]
            for digit, pos in self._duplicates(cells, grid).items():
                where = " and ".join(f"({r + 1}, {c + 1})" for r, c in pos)
                problems.append(f"Box {b + 1}: number {digit} appears at {where}.")

        return problems

    def verify(self) -> VerificationReport:
        """Check changed givens, empty cells and duplicates, in that order.

        Status is VALID SOLUTION (no problems), INCOMPLETE (only empty
        cells) or INVALID SOLUTION (a changed given or a duplicate).
        """
        givens = self._changed_givens()
        empties = self._empty_cells()
        dups = self._duplicate_problems()

        problems = givens + empties + dups
        if not problems:
            status = "VALID SOLUTION"
        elif givens or dups:
            status = "INVALID SOLUTION"
        else:    # There are empties at least
            status = "INCOMPLETE"
        return VerificationReport(status, problems)