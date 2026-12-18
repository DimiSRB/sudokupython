# sudokupython

Implementation of Hill Climbing and Iterated Local Search (ILS) for solving 9x9
Sudoku puzzles (Computational Intelligence – Practicum 1).

## Puzzle Files

The five provided puzzles are stored in `puzzles/p1.txt` through `puzzles/p5.txt`.
Each file contains nine lines of nine digits, where `0` represents an empty cell.
The loader (`load_puzzle` in `src/sudoku.py`) also accepts `.` for empty cells
and ignores spaces, tabs, and blank lines.

## Running the Solver

Run `src/main.py` from the project root. By default it loads `puzzles/p1.txt`
with `S = 2`, `patience = 10`, and `max-iterations = 100000`. To solve a
different puzzle file, pass its path as the first argument, for example:

```text
python src/main.py puzzles/p3.txt --S 2 --patience 10 --seed 42 --max-iterations 100000
```

## Tests and Experiments

- Run unit tests:
  ```text
  python -m unittest discover -s tests
  ```
- Re-run experiments and regenerate figures (requires `pandas` and `matplotlib` from `requirements.txt`):
  ```text
  python experiments/run_experiments.py
  python experiments/plot_results.py
  ```
