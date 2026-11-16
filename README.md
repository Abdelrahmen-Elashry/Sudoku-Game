# PySudoku

An object-oriented Sudoku engine in pure Python (3.10+, standard library only).
It reads puzzles from text files, validates them, solves them with a hand-written
backtracking algorithm, reports whether the solution is unique, and grades a
player's submission cell by cell.

## Requirements

- Python 3.10 or newer
- No third-party packages (`requirements.txt` is not needed)

## Usage

Run all commands from the project root.

### Solve

```
python -m pysudoku solve --file data/puzzle.txt
```

Validates the board, solves it, and reports one of:
`UNIQUE SOLUTION`, `MULTIPLE SOLUTIONS`, or `NO SOLUTION`.

### Verify a submission

```
python -m pysudoku verify --puzzle data/puzzle.txt --submission data/player_submission.txt
```

Lists every problem (changed givens, empty cells, duplicates) and ends with one of:
`VALID SOLUTION`, `INCOMPLETE`, or `INVALID SOLUTION`.

### Help

```
python -m pysudoku --help
python -m pysudoku solve --help
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success |
| 1 | Invalid or unsolvable board, or failed verification |
| 2 | Bad arguments or missing file |

## Run the tests

```
python -m unittest discover -s tests -v
```

## File format

- Empty cells are `0` or `.`
- Digits may be separated by spaces or written together: `530070000` equals `5 3 0 0 7 0 0 0 0`
- The characters `|`, `-` and `+` (dividers) are ignored, as are blank lines
- Lines starting with `#` are comments
- After cleaning there must be exactly 9 rows of 9 cells, otherwise
  `InvalidBoardFormatError` is raised with the row number and what was found

Example:

```
# Sample puzzle (0 = empty)
5 3 0 | 0 7 0 | 0 0 0
6 0 0 | 1 9 5 | 0 0 0
...
```

## How `count_solutions` stops early

`Solver.count_solutions(limit=2)` runs the same backtracking search as `solve()`,
but instead of returning at the first solution it keeps searching, counting each
complete grid it reaches. Each recursive call is given `limit - found`, the number
of solutions still missing, and the search returns as soon as the total reaches
`limit`. Because we only need to tell 0, 1 and "2 or more" apart, we stop at 2
and never count further. This matters because an empty board has about
6.7 x 10^21 solutions, which could never be enumerated.

## Project layout

```
pysudoku/
  board.py       Board: parsing, validation, printing
  solver.py      Solver: backtracking, count_solutions
  verifier.py    Verifier and VerificationReport
  exceptions.py  SudokuError and subclasses
  cli.py         argparse subcommands, all console output
tests/           unittest suites for board, solver and verifier
data/            sample puzzle, submission, multiple-solution and unsolvable boards
```

## Sample data

| File | Purpose |
| --- | --- |
| `data/puzzle.txt` | Sample puzzle with a unique solution |
| `data/player_submission.txt` | Submission with two deliberate mistakes |
| `data/multiple.txt` | Puzzle with more than one solution |
| `data/unsolvable.txt` | Valid-looking board with no solution |

## Design notes

- Internally all positions are 0-based `(row, col)`; messages are 1-based.
- `Solver` works on a copy and never modifies the board it was given.
- Only `cli.py` prints.