from __future__ import annotations
from pathlib import Path
from .exceptions import InvalidBoardFormatError


def _join_and(items: list[int]) -> str:
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(str(i) for i in items[:-1]) + f" and {items[-1]}"

class Board:
    def __init__(self, grid: list[list[int]]) -> None:
        self._grid = grid
        self._givens = {
            (r, c) for r in range(9) for c in range(9) if grid[r][c] != 0
        }

    @classmethod
    def from_file(cls, path: str | Path) -> Board:
        """Read and parse a board from a text file.

        Raises FileNotFoundError if the file is missing and
        InvalidBoardFormatError if its content is malformed.
        """
        filepath = Path(path)
        text = filepath.read_text(encoding="utf-8")
        return cls.from_string(text)

    @classmethod
    def from_string(cls, text: str) -> Board:
        """Parse a board from text.

        Accepts 0 or '.' for empty cells, optional spaces, the dividers
        '|', '-' and '+', blank lines and '#' comments. Raises
        InvalidBoardFormatError unless the result is exactly 9 rows of 9 cells.
        """
        rows = []
        for line in text.splitlines():
            line = line.strip()
            # skip blank lines and comments
            if not line or line.startswith("#"):
                continue

            # remove dividers and whitespace
            cleaned = "".join(ch for ch in line if ch not in "|-+" and not ch.isspace())
            if not cleaned:
                continue

            # convert each char to an int
            row_number = len(rows) + 1
            row = []
            for ch in cleaned:
                if ch == ".":
                    row.append(0)
                elif ch in "0123456789":
                    row.append(int(ch))
                else:
                    raise InvalidBoardFormatError(
                        f"Row {row_number} contains invalid character {ch!r}"
                    )

            # check if the grid has 9 columns
            if len(row) != 9:
                raise InvalidBoardFormatError(
                    f"Row {row_number} has {len(row)} cells, expected 9"
                )
            rows.append(row)

        # check if the grid has 9 rows
        if len(rows) != 9:
            raise InvalidBoardFormatError(f"Found {len(rows)} rows, expected 9")
        return cls(rows)

    def find_conflicts(self) -> list[str]:
        """Return messages for repeated digits in rows, columns and boxes.

        An empty list means the board breaks no rule. Messages are 1-based.
        """
        return (
            self._row_conflicts()
            + self._column_conflicts()
            + self._box_conflicts()
        )

    @property
    def grid(self) -> list[list[int]]:
        """A deep copy of the grid, so callers cannot change the board."""
        return [row[:] for row in self._grid]

    @classmethod
    def from_grid(cls, grid: list[list[int]]) -> Board:
        """Build a board from a copy of a 9x9 grid; givens are derived from the grid."""
        return cls([row[:] for row in grid])

    def get(self, r: int, c: int) -> int:
        """Return the value at 0-based (r, c); 0 means empty."""
        return self._grid[r][c]

    def is_given(self, r: int, c: int) -> bool:
        """Return True if (r, c) was a clue in the original puzzle."""
        return (r, c) in self._givens

    def empty_cells(self) -> list[tuple[int, int]]:
        """Return the 0-based (r, c) of every empty cell, in reading order."""
        return [(r, c) for r in range(9) for c in range(9) if self._grid[r][c] == 0]

    def set(self, r: int, c: int, value: int) -> None:
        """Set the value at 0-based (r, c). Does not check the Sudoku rules."""
        self._grid[r][c] = value

    def copy(self) -> Board:
        """Return an independent copy, including the set of givens."""
        new = Board([row[:] for row in self._grid])
        new._givens = set(self._givens)
        return new

    def __str__(self) -> str:
        """Pretty-print the grid with 3x3 dividers."""
        lines = []
        for r in range(9):
            if r in (3, 6):
                lines.append("------+-------+------")
            groups = []
            for start in (0, 3, 6):
                chunk = self._grid[r][start:start + 3]
                groups.append(" ".join(str(v) for v in chunk))
            lines.append(" | ".join(groups))
        return "\n".join(lines)

    def _row_conflicts(self) -> list[str]:
        conflicts = []
        for r in range(9):
            seen = {}
            for c in range(9):
                v = self._grid[r][c]
                if v == 0:
                    continue
                seen.setdefault(v, []).append(c + 1) # appends the column that the conflict happens in
            for digit, cols in seen.items():
                if len(cols) > 1:
                    conflicts.append(
                        f"Row {r + 1}: number {digit} appears in columns {_join_and(cols)}."
                    )
        return conflicts

    def _column_conflicts(self) -> list[str]:
        conflicts = []
        for c in range(9):
            seen = {}
            for r in range(9):
                v = self._grid[r][c]
                if v == 0:
                    continue
                seen.setdefault(v, []).append(r + 1)
            for digit, rows in seen.items():
                if len(rows) > 1:
                    conflicts.append(
                        f"Column {c + 1}: number {digit} appears in rows {_join_and(rows)}."
                    )
        return conflicts

    # (0,0) (0,3) (0,6)
    # (3,0) (3,3) (3,6)
    # (6,0) (6,3) (6,6)

    def _box_conflicts(self) -> list[str]:
        conflicts = []
        for br in (0, 3, 6):
            for bc in (0, 3, 6):
                seen = {}
                for r in range(br, br + 3):
                    for c in range(bc, bc + 3):
                        v = self._grid[r][c]
                        if v == 0:
                            continue
                        seen.setdefault(v, []).append((r + 1, c + 1))
                for digit, cells in seen.items():
                    if len(cells) > 1:
                        # br is always 0, 3 or 6, so this gives boxes 1 to 9
                        box_number = br + bc // 3 + 1
                        places = " and ".join(f"({r}, {c})" for r, c in cells)
                        conflicts.append(
                            f"Box {box_number}: number {digit} appears at {places}."
                        )
        return conflicts