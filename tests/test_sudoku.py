import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sudoku import Sudoku, load_puzzle

PUZZLE_PATHS = sorted((ROOT / "puzzles").glob("p*.txt"))

# 9 digits of 3x3 block
def blockDigits(grid, blockIndex):
    startRow, startCol = (blockIndex // 3) * 3, (blockIndex % 3) * 3
    return [grid[startRow + i][startCol + j] for i in range(3) for j in range(3)]


class SudokuTests(unittest.TestCase):
    def makeSudoku(self, path, seed=1):
        return Sudoku(load_puzzle(path), randomGenerator=random.Random(seed))

    # every block holds 1-9 exactly once and fixed cells are unchanged
    def assertStateIsValid(self, sudoku, puzzle):
        for blockIndex in range(9):
            self.assertEqual(sorted(blockDigits(sudoku.grid, blockIndex)),
                             list(range(1, 10)), f"block {blockIndex} invalid")
        for r in range(9):
            for c in range(9):
                if puzzle[r][c] != 0:
                    self.assertEqual(sudoku.grid[r][c], puzzle[r][c],
                                     f"fixed cell ({r},{c}) changed")

    def test_initial_state_is_valid_and_score_correct(self):
        for path in PUZZLE_PATHS:
            puzzle = load_puzzle(path)
            sudoku = self.makeSudoku(path)
            self.assertStateIsValid(sudoku, puzzle)
            self.assertEqual(sudoku.score, sudoku.fullScore(), path.name)

    def test_incremental_score_matches_full_recomputation(self):
        for path in PUZZLE_PATHS:
            puzzle = load_puzzle(path)
            sudoku = self.makeSudoku(path, seed=2)
            generator = sudoku.randomGenerator
            for _ in range(3000):
                cells = sudoku.freeCells(generator.randrange(9))
                if len(cells) < 2:
                    continue
                cellA, cellB = generator.sample(cells, 2)
                before = sudoku.score
                change = sudoku.swap(cellA, cellB)
                self.assertEqual(sudoku.score, before + change)
                self.assertEqual(sudoku.score, sudoku.fullScore(), path.name)
            self.assertStateIsValid(sudoku, puzzle)

    def test_swapping_twice_restores_the_state(self):
        for path in PUZZLE_PATHS:
            sudoku = self.makeSudoku(path, seed=3)
            cells = sudoku.freeCells(4)
            cellA, cellB = sudoku.randomGenerator.sample(cells, 2)
            gridBefore = [row[:] for row in sudoku.grid]
            scoreBefore = sudoku.score
            sudoku.swap(cellA, cellB)
            sudoku.swap(cellA, cellB)
            self.assertEqual(sudoku.grid, gridBefore)
            self.assertEqual(sudoku.score, scoreBefore)

    def test_hypothetical_change_matches_real_swap(self):
        for path in PUZZLE_PATHS:
            sudoku = self.makeSudoku(path, seed=4)
            generator = sudoku.randomGenerator
            for _ in range(2000):
                options = sudoku.free_swap_options(generator.randrange(9))
                if not options:
                    continue
                cellA, cellB = generator.choice(options)
                gridBefore = [row[:] for row in sudoku.grid]
                predicted = sudoku.hypothetical_swap_score_change(cellA, cellB)
                self.assertEqual(sudoku.grid, gridBefore, "prediction changed the grid")
                actual = sudoku.swap(cellA, cellB)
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