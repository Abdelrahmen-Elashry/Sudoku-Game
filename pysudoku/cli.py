import argparse
import random
import sys

from pysudoku.board import Board
from pysudoku.exceptions import InvalidBoardError, InvalidBoardFormatError
from pysudoku.generator import CLUES, Generator
from pysudoku.solver import Solver
from pysudoku.verifier import Verifier


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with the solve, verify and generate subcommands."""
    parser = argparse.ArgumentParser(prog="pysudoku", description="Sudoku engine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_solve = sub.add_parser("solve", help="solve a puzzle and check uniqueness")
    p_solve.add_argument("--file", required=True, help="path to the puzzle file")

    p_verify = sub.add_parser("verify", help="grade a player's submission")
    p_verify.add_argument("--puzzle", required=True, help="path to the puzzle file")
    p_verify.add_argument("--submission", required=True, help="path to the submission file")

    p_generate = sub.add_parser("generate", help="generate a puzzle with exactly one solution")
    p_generate.add_argument("--difficulty", choices=list(CLUES), default="medium",
                            help="how many clues to leave (default: medium)")
    p_generate.add_argument("--seed", type=int, help="seed to repeat the same puzzle")
    p_generate.add_argument("--output", help="also save the puzzle to this file")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the exit code (0 success, 1 bad board, 2 bad usage)."""
    parser = build_parser()
    args = parser.parse_args(argv)  # bad arguments -> argparse exits with code 2

    try:
        if args.command == "solve":
            return run_solve(args.file)
        if args.command == "generate":
            return run_generate(args.difficulty, args.seed, args.output)
        return run_verify(args.puzzle, args.submission)
    except FileNotFoundError as e:
        print(f"[!] File not found: {e.filename}")
        return 2
    except InvalidBoardFormatError as e:
        print(f"[!] Invalid board format: {e}")
        return 1

def run_generate(difficulty: str, seed: int | None, output: str | None) -> int:
    """Handle the generate command: print a new puzzle, optionally save it to a file."""
    if seed is None:
        seed = random.randrange(1_000_000)  # pick one so the puzzle can be repeated
    print(f"[+] Generating a {difficulty} puzzle (seed {seed})...")
    board = Generator(seed).generate(difficulty)

    print("\n=== GENERATED PUZZLE ===")
    print(board)
    print(f"\n[+] Clues: {81 - len(board.empty_cells())} (exactly 1 solution exists).")

    if output:
        lines = [f"# Generated puzzle: {difficulty}, seed {seed} (0 = empty)"]
        lines += ["".join(str(v) for v in row) for row in board.grid]
        with open(output, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"[+] Saved to: {output}")
    return 0

def run_verify(puzzle_path: str, submission_path: str) -> int:
    """Handle the verify command: print the report and return the exit code."""
    print(f"[+] Verifying submission: {submission_path} against puzzle: {puzzle_path}")
    puzzle = Board.from_file(puzzle_path)
    submission = Board.from_file(submission_path)

    report = Verifier(puzzle, submission).verify()

    print("\n=== VERIFICATION RESULT ===")
    print(f"Status: {report.status}")
    if report.problems:
        print(f"Problems found ({len(report.problems)}):")
        for problem in report.problems:
            print(f"  - {problem}")
    return 0 if report.status == "VALID SOLUTION" else 1

def run_solve(path: str) -> int:
    """Handle the solve command: validate, solve, report uniqueness, return the exit code."""
    print(f"[+] Loading puzzle from: {path}")
    board = Board.from_file(path)

    print("[+] Validating board configuration...", end=" ")
    try:
        solver = Solver(board)
    except InvalidBoardError as e:
        print("FAILED")
        for line in str(e).splitlines():
            print(f"[!] {line}")
        return 1
    print("OK")

    print("[+] Running Sudoku solver...")
    count = solver.count_solutions(limit=2)

    if count == 0:
        print("\n[+] Solution analysis: NO SOLUTION (the clues contradict each other).")
        return 1

    solution = solver.solve()
    print("\n=== SOLUTION FOUND ===")
    print(solution)

    if count == 1:
        print("\n[+] Solution analysis: UNIQUE SOLUTION (exactly 1 solution exists).")
    else:
        print("\n[+] Solution analysis: MULTIPLE SOLUTIONS "
              "(at least 2 solutions exist; one is shown above).")
    return 0