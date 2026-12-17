import random
from pathlib import Path
from itertools import combinations


def load_puzzle(path):
    """Lees een Sudoku in: negen regels met negen cijfers (0 is leeg)."""
    puzzle_path = Path(path)

    try:
        lines = puzzle_path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ValueError(f"Kan puzzelbestand niet lezen: {puzzle_path}") from error

    # Negeer lege regels en spaties, zodat bestanden leesbaar mogen zijn.
    lines = [line.replace(" ", "") for line in lines if line.strip()]
    if len(lines) != 9:
        raise ValueError(f"Een puzzel moet 9 regels hebben; gevonden: {len(lines)}.")

    grid = []
    for row_number, line in enumerate(lines, start=1):
        if len(line) != 9:
            raise ValueError(
                f"Regel {row_number} moet 9 cijfers hebben; gevonden: {len(line)}."
            )
        if any(character not in "0123456789." for character in line):
            raise ValueError(
                f"Regel {row_number} bevat een ongeldig teken; gebruik cijfers 0-9."
            )
        grid.append([0 if character == "." else int(character) for character in line])

    return grid


class Sudoku:
    def __init__(self, grid, random_generator=None):
        """grid: 9x9 list of ints, 0 = empty."""
        self.random_generator = random_generator or random.Random()
        self.grid = [row[:] for row in grid]
        self.is_fixed = [[value != 0 for value in row] for row in grid]
        self._fill_blocks()
        self.row_penalties = [self._line_penalty(self.row(i)) for i in range(9)]
        self.col_penalties = [self._line_penalty(self.col(i)) for i in range(9)]
        self.score = sum(self.row_penalties) + sum(self.col_penalties)

    def _fill_blocks(self):
        for block_index in range(9):
            block_start_row = (block_index // 3) * 3
            block_start_col = (block_index % 3) * 3
            fixed_digits = set()
            free_positions = self.free_cells(block_index)
            for dr in range(3):
                for dc in range(3):
                    row_index = block_start_row + dr
                    col_index = block_start_col + dc
                    if self.is_fixed[row_index][col_index]:
                        fixed_digits.add(self.grid[row_index][col_index])
            missing_digits = list(set(range(1, 10)) - fixed_digits)
            self.random_generator.shuffle(missing_digits)
            for (row_index, col_index), digit in zip(free_positions, missing_digits):
                self.grid[row_index][col_index] = digit

    def row(self, row_index):
        return self.grid[row_index]

    def col(self, col_index):
        return [self.grid[row_index][col_index] for row_index in range(9)]

    @staticmethod
    def _line_penalty(line):
        return 9 - len(set(line))

    def full_score(self):
        return (sum(self._line_penalty(self.row(i)) for i in range(9))) + sum(
            self._line_penalty(self.col(i)) for i in range(9)
        )

    def free_cells(self, block_index):
        block_start_row = (block_index // 3) * 3
        block_start_col = (block_index % 3) * 3
        free_positions = []
        for dr in range(3):
            for dc in range(3):
                row_index = block_start_row + dr
                col_index = block_start_col + dc
                if not self.is_fixed[row_index][col_index]:
                    free_positions.append((row_index, col_index))
        return free_positions

    # Returns combinations of swaps as swapping (0,0) with (1,0) is the same as the reverse.
    def free_swap_options(self, block_index):
        free_positions = self.free_cells(block_index)
        swap_options = list(combinations(free_positions, 2))
        return swap_options

    def swap(self, cell_a, cell_b):
        (row_a, col_a), (row_b, col_b) = cell_a, cell_b
        self.grid[row_a][col_a], self.grid[row_b][col_b] = (
            self.grid[row_b][col_b],
            self.grid[row_a][col_a],
        )
        score_change = 0
        for row_index in {row_a, row_b}:
            new_penalty = self._line_penalty(self.row(row_index))
            score_change += new_penalty - self.row_penalties[row_index]
            self.row_penalties[row_index] = new_penalty
        for col_index in {col_a, col_b}:
            new_penalty = self._line_penalty(self.col(col_index))
            score_change += new_penalty - self.col_penalties[col_index]
            self.col_penalties[col_index] = new_penalty
        self.score += score_change
        return score_change

    def hypothetical_swap_score_change(self, cell_a, cell_b):
        score_change = 0
        (row_a, col_a), (row_b, col_b) = cell_a, cell_b
        value_a = self.grid[row_a][col_a]
        value_b = self.grid[row_b][col_b]

        if row_a != row_b:
            new_penalty_a = self.hypothetical_line_penalty(self.row(row_a), col_a, value_b)
            score_change += new_penalty_a - self.row_penalties[row_a]
            new_penalty_b = self.hypothetical_line_penalty(self.row(row_b), col_b, value_a)
            score_change += new_penalty_b - self.row_penalties[row_b]

        if col_a != col_b:
            new_penalty_a = self.hypothetical_line_penalty(self.col(col_a), row_a, value_b)
            score_change += new_penalty_a - self.col_penalties[col_a]
            new_penalty_b = self.hypothetical_line_penalty(self.col(col_b), row_b, value_a)
            score_change += new_penalty_b - self.col_penalties[col_b]

        return score_change

    def hypothetical_line_penalty(self, line, index, new_value):
        hypothetical = line.copy()
        hypothetical[index] = new_value
        return self._line_penalty(hypothetical)