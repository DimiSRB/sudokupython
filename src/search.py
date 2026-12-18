"""Local search algorithms (Hill Climbing and Iterated Local Search) for Sudoku.

Implements a hybrid hill-climbing algorithm. Pick one of the
nine 3x3 blocks at random, evaluate all valid swaps of two non-fixed cells in
that block, and choose best swap that improves score. A short random walk of S
is done when stuck in a local optima.
"""


def iterated_local_search(
    sudoku,
    search_steps,
    max_nr_plateaus,
    max_iterations=100000,
    random_tie_break=True,
):
    """Solve a Sudoku puzzle using Iterated Local Search (ILS)."""
    counter = 0
    iterations = 0
    rng = sudoku.random_generator

    # Continue searching until a valid solution (score == 0) is reached or max iterations is hit.
    while sudoku.score != 0 and iterations < max_iterations:
        iterations += 1

        # If stuck in a local optimum or plateau for too long: start random walk.
        if counter >= max_nr_plateaus:
            random_walk(sudoku, search_steps)
            counter = 0
            continue

        block = rng.randint(0, 8)
        best_opts = []
        best_score_change = float("inf")

        # Compare every possible swap of two non-fixed digits in the randomly chosen block.
        for cell_a, cell_b in sudoku.free_swap_options(block):
            score_change = sudoku.hypothetical_swap_score_change(cell_a, cell_b)
            if score_change < best_score_change:
                best_opts = [(cell_a, cell_b)]
                best_score_change = score_change
            elif random_tie_break and score_change == best_score_change:
                best_opts.append((cell_a, cell_b))

        if not best_opts or best_score_change > 0:
            counter += 1
            continue

        # Randomly choose one of the best options.
        best_opt = best_opts[0] if len(best_opts) == 1 else rng.choice(best_opts)

        if best_score_change == 0:
            counter += 1
        else:
            counter = 0

        sudoku.swap(*best_opt)

    return sudoku, iterations


def random_walk(sudoku, number_of_steps):
    """Apply exactly S random swaps without checking the evaluation function."""
    swappable_blocks = sudoku.swappable_blocks
    if not swappable_blocks:
        return

    rng = sudoku.random_generator
    for _ in range(number_of_steps):
        block = rng.choice(swappable_blocks)
        swap_options = sudoku.free_swap_options(block)
        cell_a, cell_b = rng.choice(swap_options)
        sudoku.swap(cell_a, cell_b)
