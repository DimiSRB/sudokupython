import random
import argparse
import time
from pathlib import Path

from search import iterated_local_search
from sudoku import Sudoku, load_puzzle


def print_grid(grid, fixed=None):
    """Print een Sudoku-rooster met scheidingen tussen de 3x3-blokken."""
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
    parser = argparse.ArgumentParser(description="Lees een Sudoku-puzzel in.")
    default_path = Path(__file__).parent.parent / "puzzles" / "p5.txt"
    parser.add_argument(
        "puzzle",
        nargs="?",
        default=str(default_path),
        help="pad naar het puzzelbestand (standaard: puzzles/p5.txt)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="seed voor reproduceerbare willekeurige invulling",
    )  
    parser.add_argument(
        "--S",
        type=int,
        default=2,
        help="aantal willekeurige wissels"
    )
    parser.add_argument(
        "--patience",
        type=int,
        default=3,
        help="aantal rondes zonder verbetering"
    )
    args = parser.parse_args()
    
    puzzle = load_puzzle(args.puzzle)
    
    # Een vaste seed maakt de willekeurige invulling reproduceerbaar.
    sudoku = Sudoku(puzzle, random_generator=random.Random(args.seed))
    
    print("Sudoku na het invullen van de lege vakken:")
    print_grid(sudoku.grid, sudoku.is_fixed)
    print()
    print(f"Score: {sudoku.score}")
    print("Een score van 0 betekent dat alle rijen en kolommen uniek zijn.")
    print("===========================================================")

    start_time = time.perf_counter()
    sudoku, iterations = iterated_local_search(sudoku, args.S, max_nr_plateaus=args.patience)
    elapsed_seconds = time.perf_counter() - start_time
    print_grid(sudoku.grid, sudoku.is_fixed)
    print()
    if sudoku.score== 0:
        print(f"Score: {sudoku.score}")
        print(f"iteraties:", iterations)
        print(f"tijd:", elapsed_seconds)
    else:
        print("maximaal iteraties bereikt, geen optimale oplossing gevonden")
        print(f"Score: {sudoku.score}")
        print(f"iteraties:", iterations)
        print(f"tijd:", elapsed_seconds)

if __name__ == "__main__":
    main()
