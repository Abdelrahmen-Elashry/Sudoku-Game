<aside>
👤

**Individual project · pure Python (standard library only).**

</aside>

## Overview

You will build an object-oriented Sudoku engine that reads puzzles from text files, checks that they follow the rules, solves them with a **backtracking algorithm you write yourself**, reports whether the solution is unique, and grades a player's submitted answer cell by cell.

The program has two required modes and one bonus mode:

| Mode | Command | What it does |
| --- | --- | --- |
| Solve | `python -m pysudoku solve --file data/puzzle.txt` | Validates the board, solves it, and says whether it has 0, 1 or several solutions |
| Verify | `python -m pysudoku verify --puzzle data/puzzle.txt --submission data/player_submission.txt` | Compares a player's grid with the puzzle and lists every mistake |
| Play (bonus) | `python -m pysudoku play --file data/easy_puzzle.txt` | Interactive game in the terminal |

### What you will practise

- **Recursion and backtracking:** try a value, recurse, undo on failure.
- **Constraint checking:** rows, columns and 3×3 boxes.
- **Counting search results:** stopping early once a second solution is found.
- **File parsing:** tolerant reading of grids with dividers and spaces.
- **OOP:** `Board`, `Solver` and `Verifier` classes with clear duties.
- **CLI design:** subcommands with `argparse`, readable console output.

### The pure-Python rule

This project uses **only Python 3.10+ and its standard library**. No `pip install` of any kind.

| Allowed (standard library) | Not allowed |
| --- | --- |
| `argparse`, `pathlib`, `sys`, `copy`, `itertools`, `random`, `time` | `numpy`, `pandas` |
| `dataclasses`, `typing`, `abc`, `enum` | Any Sudoku or constraint-solver package (`py-sudoku`, `python-constraint`, OR-Tools …) |
| `unittest` for tests | `pytest`, `rich`, `pynput`, `keyboard` or any other third-party package |
| `curses` (bonus game, macOS/Linux) | Copy-pasted solver code you cannot explain line by line |

The grid is a `list[list[int]]` with `0` for an empty cell. Every check is a loop or a set you wrote.

## Functional requirements

Five capabilities make up the core project. Each lists exactly what "done" means.

### 1. Command-line entry point

- Run the package with `python -m pysudoku <command> [options]`, using `argparse` subcommands (`add_subparsers`).
- `solve --file PATH` and `verify --puzzle PATH --submission PATH` are required. `play --file PATH` is the bonus.
- `python -m pysudoku --help` and `python -m pysudoku solve --help` print usage.
- Exit code `0` on success, `1` for an invalid or unsolvable board or a failed verification, `2` for bad arguments or a missing file.

### 2. Parse and validate the board

**Parsing rules** (in `Board.from_file`):

- Empty cells are `0` or `.`.
- Digits may be separated by spaces or not: `530070000` and `5 3 0 0 7 0 0 0 0` are the same row.
- Ignore visual dividers: the characters `|`, `-` and `+` anywhere, and lines made only of them.
- Ignore blank lines and lines starting with `#`.
- After cleaning, there must be exactly **9 rows of 9 cells**. Anything else raises `InvalidBoardFormatError` with the row number and what was found, e.g. `Row 4 has 8 cells, expected 9`.
- Any other character (a letter, `10`, `*`) also raises `InvalidBoardFormatError`.

**Validation rules** (in `Board.find_conflicts()`): the starting board must not repeat a non-zero digit in any row, column or 3×3 box. Return a list of conflicts; an empty list means the board is valid. The solver must refuse an invalid board instead of trying to solve it.

Boxes are numbered 1 to 9 left to right, top to bottom. The box of cell `(r, c)` (0-based) starts at row `r // 3 * 3` and column `c // 3 * 3`.

### 3. Solve with backtracking

Implement the classic algorithm yourself:

1. Find an empty cell. If there is none, the board is solved.
2. For each digit 1–9 that does not clash with its row, column or box, place it and recurse.
3. If the recursion fails, reset the cell to `0` (backtrack) and try the next digit.
4. If no digit works, return failure to the caller.

The solver works on a **copy** of the board: solving must never change the original puzzle object.

A good solver solves the sample puzzle in well under a second. If yours takes longer, two standard improvements are:

- keep three lists of sets (`rows`, `cols`, `boxes`) so a clash check is `O(1)` instead of scanning 27 cells;
- choose the empty cell with the **fewest** legal candidates first (the MRV heuristic).

### 4. Detect uniqueness

Write `Solver.count_solutions(limit=2)`. It runs the same backtracking search but, instead of stopping at the first solution, keeps searching and stops as soon as it has found `limit` solutions.

| `count_solutions()` returns | Report |
| --- | --- |
| `0` | `NO SOLUTION` — the clues contradict each other |
| `1` | `UNIQUE SOLUTION` — a proper Sudoku puzzle |
| `2` | `MULTIPLE SOLUTIONS` — the puzzle is ambiguous |

Never count all solutions: an empty board has about 6.7 × 10²¹ of them. Stopping at 2 is what keeps this fast.

### 5. Verify a player's submission

Read the original puzzle and the player's grid (same file format), then report every problem in this order:

1. **Given cells changed:** a cell that was non-zero in the puzzle has a different value in the submission.
2. **Empty cells:** any `0` or `.` left in the submission.
3. **Duplicates:** a digit repeated in a row, a column or a box, each reported once per row/column/box.

The final status is:

- `VALID SOLUTION` — no problems at all;
- `INCOMPLETE` — only empty cells, no rule broken so far;
- `INVALID SOLUTION` — at least one changed given or duplicate.

A submission that keeps every given, has no empty cells and no duplicates **is** a correct solution by definition. You do not need to compare it with your solver's answer.

## Input files and sample outputs

Everyone must read these exact files and print output in this shape, so the same test boards work for everyone.

### Puzzle file: `data/puzzle.txt`

```
# Sample puzzle (0 = empty)
5 3 0 | 0 7 0 | 0 0 0
6 0 0 | 1 9 5 | 0 0 0
0 9 8 | 0 0 0 | 0 6 0
------+-------+------
8 0 0 | 0 6 0 | 0 0 3
4 0 0 | 8 0 3 | 0 0 1
7 0 0 | 0 2 0 | 0 0 6
------+-------+------
0 6 0 | 0 0 0 | 2 8 0
0 0 0 | 4 1 9 | 0 0 5
0 0 0 | 0 8 0 | 0 7 9
```

The same board written compactly, with dots, must parse to the same grid:

```
53..7....
6..195...
.98....6.
8...6...3
4..8.3..1
7...2...6
.6....28.
...419..5
....8..79
```

### Submission file: `data/player_submission.txt`

Same format. This sample has two deliberate mistakes: an `8` in row 2, column 3 (the correct value is 2) and an empty cell in row 9, column 1.

```
5 3 4 6 7 8 9 1 2
6 7 8 1 9 5 3 4 8
1 9 8 3 4 2 5 6 7
8 5 9 7 6 1 4 2 3
4 2 6 8 5 3 7 9 1
7 1 3 9 2 4 8 5 6
9 6 1 5 3 7 2 8 4
2 8 7 4 1 9 6 3 5
0 4 5 2 8 6 1 7 9
```

### Mode 1 output: solve and check uniqueness

```
$ python -m pysudoku solve --file data/puzzle.txt
[+] Loading puzzle from: data/puzzle.txt
[+] Validating board configuration... OK
[+] Running Sudoku solver...

=== SOLUTION FOUND ===
5 3 4 | 6 7 8 | 9 1 2
6 7 2 | 1 9 5 | 3 4 8
1 9 8 | 3 4 2 | 5 6 7
------+-------+------
8 5 9 | 7 6 1 | 4 2 3
4 2 6 | 8 5 3 | 7 9 1
7 1 3 | 9 2 4 | 8 5 6
------+-------+------
9 6 1 | 5 3 7 | 2 8 4
2 8 7 | 4 1 9 | 6 3 5
3 4 5 | 2 8 6 | 1 7 9

[+] Solution analysis: UNIQUE SOLUTION (exactly 1 solution exists).
```

The other two analysis lines are `MULTIPLE SOLUTIONS (at least 2 solutions exist; one is shown above).` and `NO SOLUTION (the clues contradict each other).` with no grid printed.

An invalid starting board stops before solving. Here the sample puzzle has an extra `5` typed into row 1, column 4:

```
[+] Validating board configuration... FAILED
[!] Row 1: number 5 appears in columns 1 and 4.
[!] Box 2: number 5 appears at (1, 4) and (2, 6).
```

### Mode 2 output: verify a submission

```
$ python -m pysudoku verify --puzzle data/puzzle.txt --submission data/player_submission.txt
[+] Verifying submission: data/player_submission.txt against puzzle: data/puzzle.txt

=== VERIFICATION RESULT ===
Status: INVALID SOLUTION
Problems found (4):
  - Row 9, Column 1: cell is empty.
  - Row 2: number 8 appears in columns 3 and 9.
  - Column 3: number 8 appears in rows 2 and 3.
  - Box 1: number 8 appears at (2, 3) and (3, 3).
```

Rows and columns are **1-based** in every message, because players count from 1. Convert from your 0-based indices only when printing.

## Architecture, milestones and test cases

Keep the board, the search and the grading in separate classes. Only `cli.py` prints anything.

<aside>
🔀

**Solve-mode flow.** `Board.from_file` (9 rows of 9 cells) → `find_conflicts()`. If the givens have duplicates → `InvalidBoardError`, print the conflicts, exit 1. Otherwise → `count_solutions()` (backtrack, stop at 2) → `0` = NO SOLUTION, `1` = UNIQUE, `2` = MULTIPLE.

</aside>

### Required project layout

```
pysudoku-project/
├── pysudoku/
│   ├── __init__.py        # exports Board, Solver, Verifier
│   ├── __main__.py        # makes `python -m pysudoku` work; calls cli.main()
│   ├── board.py           # Board: parsing, validation, printing
│   ├── solver.py          # Solver: backtracking, count_solutions
│   ├── verifier.py        # Verifier + VerificationReport
│   ├── exceptions.py      # SudokuError and subclasses
│   └── cli.py             # argparse subcommands, all console output
├── tests/
│   ├── test_board.py
│   ├── test_solver.py
│   └── test_verifier.py
├── data/
│   ├── puzzle.txt
│   └── player_submission.txt
└── README.md
```

### Class responsibilities

| Class | Public methods | Owns |
| --- | --- | --- |
| `Board` | `from_file(path)` (classmethod), `from_string(text)`, `get(r, c)`, `is_given(r, c)`, `empty_cells()`, `find_conflicts()`, `copy()`, `__str__()` | The 9×9 grid, which cells were given, the pretty print with dividers |
| `Solver` | `__init__(board)`, `solve() -> Board | None`, `count_solutions(limit=2) -> int` | The backtracking search; never changes the board it was given |
| `Verifier` | `__init__(puzzle, submission)`, `verify() -> VerificationReport` | Comparing the two grids in the order defined above |
| `VerificationReport` | a `@dataclass` with `status` and `problems: list[str]` | The result, ready for the CLI to print |

Exceptions in `exceptions.py`: `SudokuError` (base), `InvalidBoardFormatError` (bad file content) and `InvalidBoardError` (duplicates in the starting board). A missing file stays Python's own `FileNotFoundError`, caught in `cli.py`.

Rules that keep the design clean:

- Internally, use 0-based `(row, col)` everywhere. Convert to 1-based only in messages.
- Use `@property` or a method for read-only access to the grid; do not let other classes reach into `board._grid`.
- Every public method has type hints and a docstring.

### Suggested milestones

1. **Day 1 — Board.** Parsing with all the formats above, `__str__` with dividers, `find_conflicts()`. Tests first.
2. **Day 2 — Solver.** Plain backtracking on the sample puzzle, then `count_solutions(limit=2)`.
3. **Day 3 — Verifier and CLI.** The three problem types, the three statuses, both subcommands.
4. **Day 4 — Polish.** Speed-ups if needed, README, all tests green, then bonuses.

### Test cases your program must pass

Write one `unittest` test per row. Put each board in its own file under `tests/data/`.

| # | Input | Expected |
| --- | --- | --- |
| 1 | Sample `puzzle.txt` | `UNIQUE SOLUTION`, the grid shown in Mode 1 |
| 2 | The compact dotted version of the sample | Parses to exactly the same grid as case 1 |
| 3 | Sample puzzle with the `5` and `3` removed from row 1 | `MULTIPLE SOLUTIONS` |
| 4 | Row 1 = `1 2 3 4 5 6 7 8 0`, a `9` at row 2 column 9, every other cell empty | Board is valid, but `NO SOLUTION` (row 1 needs a 9 that column 9 already has) |
| 5 | Sample puzzle with an extra `5` at row 1, column 4 | `InvalidBoardError` listing the row 1 and box 2 conflicts |
| 6 | A file with only 8 rows | `InvalidBoardFormatError` |
| 7 | A row containing the letter `x` | `InvalidBoardFormatError` |
| 8 | A completely empty board | `MULTIPLE SOLUTIONS`, returned in under a second |
| 9 | Sample puzzle + sample submission | `INVALID SOLUTION`, the 4 problems shown in Mode 2 |
| 10 | Sample puzzle + the correct solution | `VALID SOLUTION`, 0 problems |
| 11 | Sample puzzle + the correct solution with one non-given cell set to `0` | `INCOMPLETE` |
| 12 | Sample puzzle + the correct solution with row 1, column 1 changed from 5 to 3 | `INVALID SOLUTION`; first problem: `Row 1, Column 1: value 3 overwrites the given number 5.` |
| 13 | Call `solve()` on a board, then inspect the original | The original board still has its empty cells |

Run all tests from the project root:

```bash
python -m unittest discover -s tests -v
```

## Deliverables, grading and bonus

### What to submit

- [ ]  A GitHub repository with the layout above, public or shared with your instructor.
- [ ]  `README.md`: how to run each command and the tests, the file format, and one paragraph explaining how `count_solutions` stops early.
- [ ]  At least the 13 test cases above as `unittest` tests, all passing with `python -m unittest discover -s tests`.
- [ ]  Sample boards in `data/`: the sample puzzle, the sample submission, one multiple-solution board and one unsolvable board.
- [ ]  No third-party imports anywhere. A `requirements.txt`, if present, must be empty.

### Grading matrix

| Criteria | Weight | What earns full marks |
| --- | --- | --- |
| Solver algorithm | 30% | Hand-written backtracking solves every valid test board correctly and quickly; the input board is never modified |
| Uniqueness and validation | 20% | Correct `NO SOLUTION` / `UNIQUE` / `MULTIPLE` result with an early stop at 2; invalid starting boards are refused with clear conflict messages |
| Parsing and file I/O | 15% | Spaces, no spaces, `.`, `|`, `-`, `+`, comments and blank lines all handled; malformed files raise `InvalidBoardFormatError` with a useful message |
| OOP and code quality | 20% | `Board`, `Solver` and `Verifier` with clear duties, encapsulated grid, type hints and docstrings, all printing in `cli.py` |
| Submission verification | 15% | Changed givens, empty cells and duplicates are all reported in the defined order with the correct final status |

Using any Sudoku or constraint-solving package scores **zero for the solver criterion**.

### Bonus challenges

1. **Terminal game (+2 stars).** `python -m pysudoku play --file data/easy_puzzle.txt`. Use the standard-library `curses` module to:
    - move around the grid with the arrow keys;
    - type `1`–`9` into empty cells, `0` or Backspace to clear one;
    - show given numbers and player numbers in different colours, and never let the player change a given;
    - press `H` for a hint (fill one correct cell), `C` to check the board with your `Verifier`, `Q` to quit.
    
    `curses` is built in on macOS and Linux. On Windows it needs an extra package, so Windows users should instead build a plain `input()` loop with commands such as `5 3 7` (row 5, column 3, value 7) and coloured output using ANSI escape codes like `\033[94m`.
    
2. **Puzzle generator (+1 star).** `python -m pysudoku generate --level easy|medium|hard --out data/new.txt`. Fill a full valid grid with your solver using a shuffled digit order (`random.shuffle`), then remove cells one at a time, putting a cell back whenever `count_solutions(limit=2)` stops returning 1. Easy keeps about 40 givens, medium about 32, hard about 26. Accept `--seed` so a run can be repeated.
3. **Speed report (+1 star).** Add `--stats` to `solve`, printing the number of recursive calls and the time taken (`time.perf_counter`). Show in the README how much the MRV heuristic reduces the call count on the same board.