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

### Generate a puzzle

```
python -m pysudoku generate --difficulty hard --seed 42 --output data/generated.txt
```

Creates a new puzzle with exactly one solution. `--difficulty` is `easy`, `medium`
(default) or `hard`; `--seed` repeats the same puzzle (a random seed is chosen and
printed when it is left out); `--output` also saves the puzzle in the file format
below, so it can be passed straight to `solve`.

### Help

```
python -m pysudoku --help
python -m pysudoku solve --help
python -m pysudoku generate --help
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

## How the generator works

`Generator.generate()` first fills an empty board with a full valid solution, trying
the digits 1 to 9 in a random order at each cell. It then visits the cells in random
order and clears one at a time. After each removal it calls
`Solver.count_solutions(limit=2)`: if exactly one solution is left the cell stays
empty, otherwise the digit is put back. It stops when the number of clues reaches the
target for the difficulty (easy 40, medium 32, hard 26). On a hard puzzle it may stop
with a few more clues than the target when no other cell can be cleared safely.
Difficulty is measured by the number of clues only, not by how hard the solving steps are.

## Project layout

```
pysudoku/
  board.py       Board: parsing, validation, printing
  solver.py      Solver: backtracking, count_solutions
  verifier.py    Verifier and VerificationReport
  generator.py   Generator: random puzzles with a unique solution
  exceptions.py  SudokuError and subclasses
  cli.py         argparse subcommands, all console output
tests/           unittest suites for board, solver, verifier and generator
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