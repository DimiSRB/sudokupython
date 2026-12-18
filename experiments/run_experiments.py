"""Run the ILS experiments and write every single run to experiments/results.csv

We run every parameter setting many times on every puzzle and store the outcome of each run (1 ILS run says almost nothing)
plot_results.py turns this data into tables and figures for the report

--- Experiments ---
grid: every combination of S (number of random swaps in the random walk) and patience (non-improving rounds before a random walk starts)
both parameters are varied together because they influence each other, so varying one at a time could be misleading

baseline: plain hill climbing. This is ILS with a patience so large that the random walk never starts, so we can see what ILS adds
"""

from pathlib import Path
import random
import sys
import time
import csv
import argparse
from multiprocessing import Pool

# make sure the script can find the modules from src/
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.search import iterated_local_search
from src.sudoku import Sudoku, load_puzzle

# Patience value that is never reached within the iteration cap, using it turns
# ILS into plain hill climbing
no_random_walk = 10**9

def run_once(job):
    """Do one complete run of ILS and return its result as a dictionary"""
    experiment, puzzle_path, search_steps, patience, seed, max_iterations = job

    # Build random start state, seed makes the run reproducible
    # the same seed always gives the same state and same search
    grid = load_puzzle(puzzle_path)
    sudoku = Sudoku(grid, random_generator=random.Random(seed))

    # time only the search itself
    start_time = time.perf_counter()
    sudoku, iterations = iterated_local_search(
        sudoku,
        search_steps,
        max_nr_plateaus=patience,
        max_iterations=max_iterations
    )
    seconds = time.perf_counter() - start_time

    # one row of the results file
    return {
        "experiment": experiment,
        "puzzle": Path(puzzle_path).stem,
        "S": search_steps,
        "patience": "inf" if patience == no_random_walk else patience,
        "seed": seed,
        "success": sudoku.score == 0,
        "iterations": iterations,
        "seconds": seconds,
        "final_score": sudoku.score,
    }

def build_jobs(puzzle_paths, repeats, max_iterations, quick):
    """Make the list of all runs to execute
    Each setting starts from the same set of random start states
    """
    # Parameter values to test
    # Quick mode uses a tiny grid to check that the scripts work
    s_values = [1, 2, 3, 5, 10] if not quick else [1, 2]
    patience_values = [1, 3, 10, 30] if not quick else [3, 10]
    seeds = [1000 + i for i in range(repeats)]

    jobs = []
    for path in puzzle_paths:
        for seed in seeds:
            # grid experiment: every combination of S and patience
            for s in s_values:
                for patience in patience_values:
                    jobs.append(("grid", path, s, patience, seed, max_iterations))
            # baseline: plain hill climbing, we use 1 as a placeholder value because S is irrelevant here
            jobs.append(("baseline", path, 1, no_random_walk, seed, max_iterations))
    return jobs

def main():
    # Command-line options
    parser = argparse.ArgumentParser(description="Run the ILS experiments.")
    parser.add_argument("--repeats", type=int, default=30, help="runs per setting")
    parser.add_argument("--max-iterations", type=int, default=20000,
                        help="iteration cap per run (a run that hits it counts as failed)")
    parser.add_argument("--quick", action="store_true", help="small test run")
    parser.add_argument("--workers", type=int, default=None, help="parallel processes")
    args = parser.parse_args()

    # use all puzzles in the puzzles/ folder
    puzzle_paths = sorted((PROJECT_ROOT / "puzzles").glob("p*.txt"))
    repeats = 3 if args.quick else args.repeats
    jobs = build_jobs(puzzle_paths, repeats, args.max_iterations, args.quick)
    print(f"{len(jobs)} runs on {len(puzzle_paths)} puzzles")

    # execute all runs
    # Pool spreads them over several CPU cores making the experiment finish sooner
    results = []
    with Pool(args.workers) as pool:
        for i, result in enumerate(pool.imap_unordered(run_once, jobs, chunksize=4), 1):
            results.append(result)
            if i % 100 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} done")

    # write one row per run
    # plot_results.py reads this file
    output_path = Path(__file__).with_name("results.csv")
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved {len(results)} runs to {output_path}")


if __name__ == "__main__":
    main()