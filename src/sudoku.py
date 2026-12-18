"""Sudoku state representation and helper utilities for local search.

A problem state is always a completely filled 9x9 grid where every 3x3 block
contains the digits 1 through 9 exactly once. The local search operator swaps
two non-fixed cells within the same 3x3 block, preserving this block invariant
automatically. The evaluation function counts how many digits from 1 to 9 are
missing in each row and column, and updates incrementally in O(1) time per swap.
"""

import random
from itertools import combinations
from pathlib import Path


def load_puzzle(path):
    """Load a Sudoku puzzle file as a 9x9 list of integers.

    Expects nine non-empty lines with nine characters each: digits '1'-'9' for
    fixed clues and '0' or '.' for empty cells. Spaces, tabs, and blank lines
    are ignored so puzzle files can be formatted cleanly.
    """
    puzzle_path = Path(path)

    # Read the full text file and raise a clear ValueError on I/O failure.
    try:
        raw_lines = puzzle_path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ValueError(f"Could not read puzzle file: {puzzle_path}") from error

    # Strip all whitespace within lines and skip empty lines.
    lines = ["".join(line.split()) for line in raw_lines if line.strip()]
    if len(lines) != 9:
        raise ValueError(f"A puzzle must have 9 rows; found {len(lines)}.")

    # Validate row length and allowed characters, then convert to integers.
    grid = []
    for row_number, line in enumerate(lines, start=1):
        if len(line) != 9:
            raise ValueError(
                f"Row {row_number} must have 9 characters; found {len(line)}."
            )
        if any(character not in "0123456789." for character in line):
            raise ValueError(
                f"Row {row_number} contains an invalid character; use digits 0-9 or '.'."
            )
        grid.append([0 if character == "." else int(character) for character in line])

    return grid


class Sudoku:
    """Completely filled 9x9 Sudoku state with O(1) incremental score updates."""

    def __init__(self, grid, random_generator=None):
        """Initialize a valid random starting state from a puzzle grid.

        Parameters
        ----------
        grid : list[list[int]]
            9x9 grid where 0 denotes an empty (free) cell and 1-9 denotes a
            fixed clue from the puzzle.
        random_generator : random.Random | None
            Optional RNG instance for reproducible runs.
        """
        self.random_generator = random_generator or random.Random()

        # Deep-copy the grid so the caller's input puzzle is never mutated.
        self.grid = [row[:] for row in grid]

        # Record which cells are fixed clues and therefore cannot be swapped.
        self.is_fixed = [[value != 0 for value in row] for row in grid]

        # Precompute free cells and valid swap pairs per 3x3 block once.
        # Since fixed cells never change, this avoids recomputing on every iteration.
        self._free_cells = tuple(self._compute_free_cells(block) for block in range(9))
        self._swap_options = tuple(
            tuple(combinations(self._free_cells[block], 2)) for block in range(9)
        )
        # Track blocks that have at least two free cells (i.e., at least one valid swap).
        self.swappable_blocks = tuple(
            block for block in range(9) if self._swap_options[block]
        )

        # Randomly fill every 3x3 block with its missing digits from 1..9.
        self._fill_blocks()

        # Track digit frequency counts per row and column (index 0 unused).
        # This enables O(1) incremental score evaluation and updates.
        self.row_counts = [[0] * 10 for _ in range(9)]
        self.col_counts = [[0] * 10 for _ in range(9)]
        for row_index in range(9):
            row = self.grid[row_index]
            row_count = self.row_counts[row_index]
            for col_index in range(9):
                digit = row[col_index]
                row_count[digit] += 1
                self.col_counts[col_index][digit] += 1

        # Compute the initial penalty (number of missing digits) per row and column.
        self.row_penalties = [
            sum(1 for digit in range(1, 10) if self.row_counts[i][digit] == 0)
            for i in range(9)
        ]
        self.col_penalties = [
            sum(1 for digit in range(1, 10) if self.col_counts[i][digit] == 0)
            for i in range(9)
        ]

        # Total evaluation score is the sum of all row and column penalties (0 = solved).
        self.score = sum(self.row_penalties) + sum(self.col_penalties)

    def _compute_free_cells(self, block_index):
        """Return all (row, col) coordinates of non-fixed cells in a 3x3 block."""
        block_start_row = (block_index // 3) * 3
        block_start_col = (block_index % 3) * 3
        free_positions = []
        for dr in range(3):
            for dc in range(3):
                row_index = block_start_row + dr
                col_index = block_start_col + dc
                if not self.is_fixed[row_index][col_index]:
                    free_positions.append((row_index, col_index))
        return tuple(free_positions)

    def _fill_blocks(self):
        """Fill all free cells in each 3x3 block randomly with its missing digits 1-9."""
        for block_index in range(9):
            block_start_row = (block_index // 3) * 3
            block_start_col = (block_index % 3) * 3

            # Collect digits that are already fixed in this block.
            fixed_digits = set()
            for dr in range(3):
                for dc in range(3):
                    row_index = block_start_row + dr
                    col_index = block_start_col + dc
                    if self.is_fixed[row_index][col_index]:
                        fixed_digits.add(self.grid[row_index][col_index])

            # Shuffle the remaining missing digits and assign them to the free cells.
            missing_digits = [digit for digit in range(1, 10) if digit not in fixed_digits]
            self.random_generator.shuffle(missing_digits)
            for (row_index, col_index), digit in zip(
                self._free_cells[block_index], missing_digits
            ):
                self.grid[row_index][col_index] = digit

    def row(self, row_index):
        """Return the list of 9 values in the specified row."""
        return self.grid[row_index]

    def col(self, col_index):
        """Return a list of the 9 values in the specified column."""
        return [self.grid[row_index][col_index] for row_index in range(9)]

    @staticmethod
    def _line_penalty(line):
        """Count how many of the 9 digits are missing from a single row or column."""
        return 9 - len(set(line))

    def full_score(self):
        """Recompute the full evaluation score from scratch (used for verification in tests)."""
        return sum(self._line_penalty(self.row(i)) for i in range(9)) + sum(
            self._line_penalty(self.col(i)) for i in range(9)
        )

    def free_cells(self, block_index):
        """Return the precomputed non-fixed cell coordinates for a 3x3 block."""
        return self._free_cells[block_index]

    def free_swap_options(self, block_index):
        """Return all unique pairs of free cells within a 3x3 block that can be swapped.

        Uses combinations rather than permutations because swapping (a, b) is
        identical to swapping (b, a).
        """
        return self._swap_options[block_index]

    def swap(self, cell_a, cell_b):
        """Swap two cells within the same block and update counts and score in O(1) time.

        Only the affected rows (when the cells are on different rows) and
        affected columns (when they are in different columns) are updated.
        Returns the score change (new_score - old_score).
        """
        (row_a, col_a), (row_b, col_b) = cell_a, cell_b
        value_a = self.grid[row_a][col_a]
        value_b = self.grid[row_b][col_b]

        # Perform the swap in the 9x9 grid.
        self.grid[row_a][col_a] = value_b
        self.grid[row_b][col_b] = value_a

        if value_a == value_b:
            return 0

        score_change = 0

        # Update both affected rows (cells on the same row leave that row's multiset unchanged).
        if row_a != row_b:
            counts_a = self.row_counts[row_a]
            # Removing the last copy of value_a adds +1 penalty; adding a missing value_b gives -1.
            delta_a = (counts_a[value_a] == 1) - (counts_a[value_b] == 0)
            counts_a[value_a] -= 1
            counts_a[value_b] += 1
            self.row_penalties[row_a] += delta_a
            score_change += delta_a

            counts_b = self.row_counts[row_b]
            delta_b = (counts_b[value_b] == 1) - (counts_b[value_a] == 0)
            counts_b[value_b] -= 1
            counts_b[value_a] += 1
            self.row_penalties[row_b] += delta_b
            score_change += delta_b

        # Update both affected columns (cells in the same column leave its multiset unchanged).
        if col_a != col_b:
            counts_a = self.col_counts[col_a]
            delta_a = (counts_a[value_a] == 1) - (counts_a[value_b] == 0)
            counts_a[value_a] -= 1
            counts_a[value_b] += 1
            self.col_penalties[col_a] += delta_a
            score_change += delta_a

            counts_b = self.col_counts[col_b]
            delta_b = (counts_b[value_b] == 1) - (counts_b[value_a] == 0)
            counts_b[value_b] -= 1
            counts_b[value_a] += 1
            self.col_penalties[col_b] += delta_b
            score_change += delta_b

        self.score += score_change
        return score_change

    def hypothetical_swap_score_change(self, cell_a, cell_b):
        """Compute the exact score change of a candidate swap in O(1) without mutating state.

        A negative return value indicates an improvement, 0 indicates an equal
        score (plateau move), and a positive value indicates a worsening move.
        """
        (row_a, col_a), (row_b, col_b) = cell_a, cell_b
        value_a = self.grid[row_a][col_a]
        value_b = self.grid[row_b][col_b]

        if value_a == value_b:
            return 0

        score_change = 0

        # Evaluate the impact on both rows if the two cells are in different rows.
        if row_a != row_b:
            counts_a = self.row_counts[row_a]
            counts_b = self.row_counts[row_b]
            score_change += (counts_a[value_a] == 1) - (counts_a[value_b] == 0)
            score_change += (counts_b[value_b] == 1) - (counts_b[value_a] == 0)

        # Evaluate the impact on both columns if the two cells are in different columns.
        if col_a != col_b:
            counts_a = self.col_counts[col_a]
            counts_b = self.col_counts[col_b]
            score_change += (counts_a[value_a] == 1) - (counts_a[value_b] == 0)
            score_change += (counts_b[value_b] == 1) - (counts_b[value_a] == 0)

        return score_change
