from pathlib import Path
import random
import sys
import time
import csv
import argparse
from multiprocessing import Pool

# Zorg dat dit script de modules uit src/ kan vinden.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.search import iterated_local_search
from src.sudoku import Sudoku, load_puzzle

no_random_walk = 10**9

def run_once(job):
    experiment, puzzle_path, search_steps, patience, seed, max_iterations = job
    grid = load_puzzle(puzzle_path)
    sudoku = Sudoku(grid, randomGenerator=random.Random(seed))

    start_time = time.perf_counter()
    sudoku, iterations = iterated_local_search(
        sudoku,
        search_steps,
        max_nr_plateaus=patience,
        max_iterations=max_iterations
    )
    seconds = time.perf_counter() - start_time

    return {
        "experiment": experiment,
        "puzzle": Path(puzzle_path).stem,
        "S": search_steps,
        "patience": patience,
        "seed": seed,
        "success": sudoku.score == 0,
        "iterations": iterations,
        "seconds": seconds,
        "final_score": sudoku.score,
    }

def build_jobs(puzzle_paths, repeats, max_iterations, quick):
    """Make the list of all runs. Same seeds are used for every setting (fair comparison)."""
    s_values = [1, 2, 3, 5, 10] if not quick else [1, 2]
    patience_values = [1, 3, 10, 30] if not quick else [3, 10]
    default_patience = 3
    default_s = 2 
    seeds = [1000 + i for i in range(repeats)]

    jobs = []
    for path in puzzle_paths:
        for seed in seeds:
            for s in s_values:
                jobs.append(("s_sweep", path, s, default_patience, seed, max_iterations))
            for patience in patience_values:
                jobs.append(("patience_sweep", path, default_s, patience, seed, max_iterations))
            jobs.append(("baseline", path, default_s, no_random_walk, seed, max_iterations))
    return jobs

def main():
    parser = argparse.ArgumentParser(description="Run the ILS experiments.")
    parser.add_argument("--repeats", type=int, default=30, help="runs per setting")
    parser.add_argument("--max-iterations", type=int, default=20000,
                        help="iteration cap per run (a run that hits it counts as failed)")
    parser.add_argument("--quick", action="store_true", help="small test run")
    parser.add_argument("--workers", type=int, default=None, help="parallel processes")
    args = parser.parse_args()

    puzzle_paths = sorted((PROJECT_ROOT / "puzzles").glob("p*.txt"))
    repeats = 3 if args.quick else args.repeats
    jobs = build_jobs(puzzle_paths, repeats, args.max_iterations, args.quick)
    print(f"{len(jobs)} runs on {len(puzzle_paths)} puzzles")

    results = []
    with Pool(args.workers) as pool:
        for i, result in enumerate(pool.imap_unordered(run_once, jobs, chunksize=4), 1):
            results.append(result)
            if i % 100 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} done")

    output_path = Path(__file__).with_name("results.csv")
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved {len(results)} runs to {output_path}")


if __name__ == "__main__":
    main()