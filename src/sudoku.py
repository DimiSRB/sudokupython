import random
from pathlib import Path
from itertools import combinations


def load_puzzle(path):
    """Lees een Sudoku in: negen regels met negen cijfers (0 is leeg)."""
    puzzle_path = Path(path)

    try:
        lines = puzzle_path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ValueError(f"Kan puzzelbestand niet lezen: {puzzle_path}") from error

    # Negeer lege regels en spaties, zodat bestanden leesbaar mogen zijn.
    lines = [line.replace(" ", "") for line in lines if line.strip()]
    if len(lines) != 9:
        raise ValueError(f"Een puzzel moet 9 regels hebben; gevonden: {len(lines)}.")

    grid = []
    for row_number, line in enumerate(lines, start=1):
        if len(line) != 9:
            raise ValueError(
                f"Regel {row_number} moet 9 cijfers hebben; gevonden: {len(line)}."
            )
        if any(character not in "0123456789." for character in line):
            raise ValueError(
                f"Regel {row_number} bevat een ongeldig teken; gebruik cijfers 0-9."
            )
        grid.append([0 if character == "." else int(character) for character in line])

    return grid


class Sudoku:
    def __init__(self, grid, randomGenerator=None):
        """grid: 9x9 list of ints, 0 = empty."""
        self.randomGenerator = randomGenerator or random.Random()
        self.grid = [row[:] for row in grid]
        self.isFixed = [[value != 0 for value in row] for row in grid]
        self._fillBlocks()
        self.rowPenalties = [self._linePenalty(self.row(i)) for i in range(9)]
        self.colPenalties = [self._linePenalty(self.col(i)) for i in range(9)]
        self.score = sum(self.rowPenalties) + sum(self.colPenalties)

    def _fillBlocks(self):
        for blockIndex in range(9):
            blockStartRow = (blockIndex // 3) * 3
            blockStartCol = (blockIndex % 3) * 3
            fixedDigits = set()
            freePositions = self.freeCells(blockIndex)
            for dr in range(3):
                for dc in range(3):
                    rowIndex = blockStartRow + dr
                    colIndex = blockStartCol + dc
                    if self.isFixed[rowIndex][colIndex]:
                        fixedDigits.add(self.grid[rowIndex][colIndex])
            missingDigits = list(set(range(1, 10)) - fixedDigits)
            self.randomGenerator.shuffle(missingDigits)
            for (rowIndex, colIndex), digit in zip(freePositions, missingDigits):
                self.grid[rowIndex][colIndex] = digit

    def row(self, rowIndex):
        return self.grid[rowIndex]

    def col(self, colIndex):
        return [self.grid[rowIndex][colIndex] for rowIndex in range(9)]

    @staticmethod
    def _linePenalty(line):
        return 9 - len(set(line))

    def fullScore(self):
        return (sum(self._linePenalty(self.row(i)) for i in range(9))) + sum(
            self._linePenalty(self.col(i)) for i in range(9)
        )

    def freeCells(self, blockIndex):
        blockStartRow = (blockIndex // 3) * 3
        blockStartCol = (blockIndex % 3) * 3
        freePositions = []
        for dr in range(3):
            for dc in range(3):
                rowIndex = blockStartRow + dr
                colIndex = blockStartCol + dc
                if not self.isFixed[rowIndex][colIndex]:
                    freePositions.append((rowIndex, colIndex))
        return freePositions

    # Returns combinations of swaps as swapping (0,0) with (1,0) is the same as the reverse.
    def free_swap_options(self, blockIndex):
        freePositions = self.freeCells(blockIndex)
        swapOptions = list(combinations(freePositions, 2))
        return swapOptions

    def swap(self, cellA, cellB):
        (rowA, colA), (rowB, colB) = cellA, cellB
        self.grid[rowA][colA], self.grid[rowB][colB] = (
            self.grid[rowB][colB],
            self.grid[rowA][colA],
        )
        scoreChange = 0
        for rowIndex in {rowA, rowB}:
            newPenalty = self._linePenalty(self.row(rowIndex))
            scoreChange += newPenalty - self.rowPenalties[rowIndex]
            self.rowPenalties[rowIndex] = newPenalty
        for colIndex in {colA, colB}:
            newPenalty = self._linePenalty(self.col(colIndex))
            scoreChange += newPenalty - self.colPenalties[colIndex]
            self.colPenalties[colIndex] = newPenalty
        self.score += scoreChange
        return scoreChange

    def hypothetical_swap_score_change(self, cellA, cellB):
        scoreChange = 0
        (rowA, colA), (rowB, colB) = cellA, cellB
        valueA = self.grid[rowA][colA]
        valueB = self.grid[rowB][colB]

        if rowA != rowB:
            newPenaltyA = self.hypothetical_line_penalty(self.row(rowA), colA, valueB)
            scoreChange += newPenaltyA - self.rowPenalties[rowA]
            newPenaltyB = self.hypothetical_line_penalty(self.row(rowB), colB, valueA)
            scoreChange += newPenaltyB - self.rowPenalties[rowB]

        if colA != colB:
            newPenaltyA = self.hypothetical_line_penalty(self.col(colA), rowA, valueB)
            scoreChange += newPenaltyA - self.colPenalties[colA]
            newPenaltyB = self.hypothetical_line_penalty(self.col(colB), rowB, valueA)
            scoreChange += newPenaltyB - self.colPenalties[colB]

        return scoreChange

    def hypothetical_line_penalty(self, line, index, newValue):
        hypothetical = line.copy()
        hypothetical[index] = newValue
        return self._linePenalty(hypothetical)
