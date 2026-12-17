from pathlib import Path
import random
import sys
import time
import csv

# Zorg dat dit script de modules uit src/ kan vinden.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.search import iterated_local_search
from src.sudoku import Sudoku, load_puzzle


def run_once(puzzle_path, search_steps, patience, seed):
    grid = load_puzzle(puzzle_path)
    sudoku = Sudoku(grid, randomGenerator=random.Random(seed))

    start_time = time.perf_counter()
    sudoku, iterations = iterated_local_search(
        sudoku,
        search_steps,
        max_nr_plateaus=patience,
    )
    seconds = time.perf_counter() - start_time

    return {
        "puzzle": Path(puzzle_path).stem,
        "S": search_steps,
        "patience": patience,
        "seed": seed,
        "success": sudoku.score == 0,
        "iterations": iterations,
        "seconds": seconds,
        "final_score": sudoku.score,
    }

if __name__ == "__main__":
    puzzle_paths = sorted((PROJECT_ROOT / "puzzles").glob("p*.txt"))
    search_steps_values = [1, 2, 5]
    patience = 3
    repeats = 3
    results = []

    for puzzle_path in puzzle_paths:
        for search_steps in search_steps_values:
            for run_number in range(repeats):
                seed = 42 + run_number
                result = run_once(
                    puzzle_path,
                    search_steps=search_steps,
                    patience=patience,
                    seed=seed,
                )
                results.append(result)
                print(result)

    output_path = Path(__file__).with_name("results.csv")
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print(f"Opgeslagen: {len(results)} runs in {output_path}")