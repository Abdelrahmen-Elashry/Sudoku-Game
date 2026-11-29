class SudokuError(Exception):
    """Base class for all Sudoku errors."""

class InvalidBoardFormatError(SudokuError):
    """The file content is malformed (wrong row count, bad character)."""

class InvalidBoardError(SudokuError):
    """The starting board repeats a digit in a row, column or box."""

class InvalidDifficultyError(SudokuError):
    """The requested difficulty is not one of the known levels."""