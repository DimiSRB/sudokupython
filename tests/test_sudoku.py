import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sudoku import Sudoku, load_puzzle

PUZZLE_PATHS = sorted((ROOT / "puzzles").glob("p*.txt"))

# 9 digits of 3x3 block
def block_digits(grid, block_index):
    start_row, start_col = (block_index // 3) * 3, (block_index % 3) * 3
    return [grid[start_row + i][start_col + j] for i in range(3) for j in range(3)]


class SudokuTests(unittest.TestCase):
    def make_sudoku(self, path, seed=1):
        return Sudoku(load_puzzle(path), random_generator=random.Random(seed))

    # every block holds 1-9 exactly once and fixed cells are unchanged
    def assert_state_is_valid(self, sudoku, puzzle):
        for block_index in range(9):
            self.assertEqual(sorted(block_digits(sudoku.grid, block_index)), list(range(1, 10)), f"block {block_index} invalid")
        for r in range(9):
            for c in range(9):
                if puzzle[r][c] != 0:
                    self.assertEqual(sudoku.grid[r][c], puzzle[r][c], f"fixed cell ({r},{c}) changed")

    def test_initial_state_is_valid_and_score_correct(self):
        for path in PUZZLE_PATHS:
            puzzle = load_puzzle(path)
            sudoku = self.make_sudoku(path)
            self.assert_state_is_valid(sudoku, puzzle)
            self.assertEqual(sudoku.score, sudoku.full_score(), path.name)

    def test_incremental_score_matches_full_recomputation(self):
        for path in PUZZLE_PATHS:
            puzzle = load_puzzle(path)
            sudoku = self.make_sudoku(path, seed=2)
            generator = sudoku.random_generator
            for _ in range(3000):
                cells = sudoku.free_cells(generator.randrange(9))
                if len(cells) < 2:
                    continue
                cell_a, cell_b = generator.sample(cells, 2)
                before = sudoku.score
                change = sudoku.swap(cell_a, cell_b)
                self.assertEqual(sudoku.score, before + change)
                self.assertEqual(sudoku.score, sudoku.full_score(), path.name)
            self.assert_state_is_valid(sudoku, puzzle)

    def test_swapping_twice_restores_the_state(self):
        for path in PUZZLE_PATHS:
            sudoku = self.make_sudoku(path, seed=3)
            cells = sudoku.free_cells(4)
            cell_a, cell_b = sudoku.random_generator.sample(cells, 2)
            grid_before = [row[:] for row in sudoku.grid]
            score_before = sudoku.score
            sudoku.swap(cell_a, cell_b)
            sudoku.swap(cell_a, cell_b)
            self.assertEqual(sudoku.grid, grid_before)
            self.assertEqual(sudoku.score, score_before)

    def test_hypothetical_change_matches_real_swap(self):
        for path in PUZZLE_PATHS:
            sudoku = self.make_sudoku(path, seed=4)
            generator = sudoku.random_generator
            for _ in range(2000):
                options = sudoku.free_swap_options(generator.randrange(9))
                if not options:
                    continue
                cell_a, cell_b = generator.choice(options)
                grid_before = [row[:] for row in sudoku.grid]
                predicted = sudoku.hypothetical_swap_score_change(cell_a, cell_b)
                self.assertEqual(sudoku.grid, grid_before, "prediction changed the grid")
                actual = sudoku.swap(cell_a, cell_b)
                self.assertEqual(predicted, actual, path.name)

    def test_solved_sudoku_has_score_zero(self):
        solved = [
            [5, 3, 4, 6, 7, 8, 9, 1, 2], [6, 7, 2, 1, 9, 5, 3, 4, 8],
            [1, 9, 8, 3, 4, 2, 5, 6, 7], [8, 5, 9, 7, 6, 1, 4, 2, 3],
            [4, 2, 6, 8, 5, 3, 7, 9, 1], [7, 1, 3, 9, 2, 4, 8, 5, 6],
            [9, 6, 1, 5, 3, 7, 2, 8, 4], [2, 8, 7, 4, 1, 9, 6, 3, 5],
            [3, 4, 5, 2, 8, 6, 1, 7, 9],
        ]
        self.assertEqual(Sudoku(solved).score, 0)


if __name__ == "__main__":
    unittest.main()