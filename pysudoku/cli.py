import argparse
import sys

from pysudoku.board import Board
from pysudoku.exceptions import InvalidBoardError, InvalidBoardFormatError
from pysudoku.solver import Solver
from pysudoku.verifier import Verifier


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with the solve and verify subcommands."""
    parser = argparse.ArgumentParser(prog="pysudoku", description="Sudoku engine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_solve = sub.add_parser("solve", help="solve a puzzle and check uniqueness")
    p_solve.add_argument("--file", required=True, help="path to the puzzle file")

    p_verify = sub.add_parser("verify", help="grade a player's submission")
    p_verify.add_argument("--puzzle", required=True, help="path to the puzzle file")
    p_verify.add_argument("--submission", required=True, help="path to the submission file")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the exit code (0 success, 1 bad board, 2 bad usage)."""
    parser = build_parser()
    args = parser.parse_args(argv)  # bad arguments -> argparse exits with code 2

    try:
        if args.command == "solve":
            return run_solve(args.file)
        return run_verify(args.puzzle, args.submission)
    except FileNotFoundError as e:
        print(f"[!] File not found: {e.filename}")
        return 2
    except InvalidBoardFormatError as e:
        print(f"[!] Invalid board format: {e}")
        return 1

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