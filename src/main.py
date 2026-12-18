import argparse
import random
import time
from pathlib import Path

from search import iterated_local_search
from sudoku import Sudoku, load_puzzle


def print_grid(grid, fixed=None):
    """Print a 9x9 Sudoku grid with 3x3 block dividers. Fixed cells are written as '[x]'.'"""
    for row_index, row in enumerate(grid):
        if row_index > 0 and row_index % 3 == 0:
            print("------+-------+------")

        cells = []
        for col_index, value in enumerate(row):
            cell = str(value) if value != 0 else "."
            if fixed and fixed[row_index][col_index]:
                cell = f"[{cell}]"
            cells.append(cell)
        print(
            " ".join(cells[0:3])
            + " | "
            + " ".join(cells[3:6])
            + " | "
            + " ".join(cells[6:9])
        )


def main():
    """Parse CLI arguments, load a puzzle file, run ILS, and print the result."""
    parser = argparse.ArgumentParser(
        description="Solve a Sudoku puzzle using Iterated Local Search (ILS)."
    )
    default_path = Path(__file__).parent.parent / "puzzles" / "p1.txt"
    parser.add_argument(
        "puzzle",
        nargs="?",
        default=str(default_path),
        help="path to the puzzle file (default: puzzles/p1.txt)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="random seed for initialization and search (default: 42)",
    )
    parser.add_argument(
        "--S",
        type=int,
        default=2,
        help="number of random swaps during each random walk (default: 2)",
    )
    parser.add_argument(
        "--patience",
        type=int,
        default=10,
        help="non-improving iterations before triggering a random walk (default: 10)",
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=100000,
        help="maximum number of iterations as stopping criterion (default: 100000)",
    )
    args = parser.parse_args()

    puzzle = load_puzzle(args.puzzle)
    sudoku = Sudoku(puzzle, random_generator=random.Random(args.seed))

    print("Sudoku after randomly filling empty cells:")
    print_grid(sudoku.grid, sudoku.is_fixed)
    print()
    print(f"Initial score: {sudoku.score}")
    print("A score of 0 means every row, column, and 3x3 block contains 1-9 once.")
    print("===========================================================")

    # Measure only the search runtime.
    start_time = time.perf_counter()
    sudoku, iterations = iterated_local_search(
        sudoku,
        args.S,
        max_nr_plateaus=args.patience,
        max_iterations=args.max_iterations,
    )
    elapsed_seconds = time.perf_counter() - start_time

    print_grid(sudoku.grid, sudoku.is_fixed)
    print()
    if sudoku.score == 0:
        print("Solution found!")
    else:
        print("Maximum iterations reached; no optimal solution found.")
    print(f"Final score: {sudoku.score}")
    print(f"Iterations: {iterations}")
    print(f"Time: {elapsed_seconds:.4f} seconds")


if __name__ == "__main__":
    main()
