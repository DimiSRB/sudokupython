

def iterated_local_search(sudoku, search_steps, max_nr_plateaus, max_iterations=100000):
    counter = 0
    iterations = 0
    while sudoku.score != 0 and iterations < max_iterations:
        iterations += 1
        
        if counter >= max_nr_plateaus:
            random_walk(sudoku, search_steps)
            counter = 0
            continue

        block = sudoku.random_generator.randint(0, 8)
        best_opt = None
        best_score_change = float("inf")
        for cell_a, cell_b in sudoku.free_swap_options(block):
            score_change = sudoku.hypothetical_swap_score_change(cell_a, cell_b)
            if score_change < best_score_change:
                best_opt = (cell_a, cell_b)
                best_score_change = score_change

        if best_opt is None or best_score_change > 0:
            counter += 1
            continue

        if best_score_change == 0:
            counter += 1
        else:
            counter = 0
            
        sudoku.swap(*best_opt)
        
    return sudoku, iterations


def random_walk(sudoku, number_of_steps):
    for _ in range(number_of_steps):
        block = sudoku.random_generator.randint(0, 8)
        swap_options = sudoku.free_swap_options(block)

        if not swap_options:
            continue

        cellA, cellB = sudoku.random_generator.choice(swap_options)
        sudoku.swap(cellA, cellB)
