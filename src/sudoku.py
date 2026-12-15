import random

class Sudoku:
    def __init__(self, grid, randomGenerator=None):
        """grid: 9x9 list of ints, 0 = empty."""
        self.randomGenerator = randomGenerator or random.Random()
        self.grid = [row[:] for row in grid]
        self.isFixed = [[ value != 0 for value in row] for row in grid]
        self._fillBlocks()
        self.rowPenalties = [self._linePenalty(self.row(i)) for i in range(9)]
        self.colPenalties = [self._linePenalty(self.col(i)) for i in range(9)]
        self.score = sum (self.rowPenalties) + sum(self.colPenalties)
    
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
        return (sum(self._linePenalty(self.row(i)) for i in range(9))) + sum(self._linePenalty(self.col(i)) for i in range (9))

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

    def swap(self, cellA, cellB):
        (rowA, colA), (rowB, colB) = cellA, cellB
        self.grid[rowA][colA], self.grid[rowB][colB] = self.grid[rowB][colB], self.grid[rowA][colA]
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
    

if __name__ == "__main__":
    puzzle = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]
    generator = random.Random(42)          # fixed seed: same result every run
    sudoku = Sudoku(puzzle, generator)

    def checkStateIsValid():
        """Every block holds 1-9 once, and fixed cells are unchanged."""
        for blockIndex in range(9):
            startRow, startCol = (blockIndex // 3) * 3, (blockIndex % 3) * 3
            digits = [sudoku.grid[startRow + i][startCol + j]
                      for i in range(3) for j in range(3)]
            assert sorted(digits) == list(range(1, 10)), f"block {blockIndex} is invalid"
        for r in range(9):
            for c in range(9):
                if puzzle[r][c] != 0:
                    assert sudoku.grid[r][c] == puzzle[r][c], f"fixed cell ({r},{c}) changed"

    # 1. State after initialisation
    for row in sudoku.grid:
        print(row)
    print("start score:", sudoku.score)
    checkStateIsValid()
    assert sudoku.score == sudoku.fullScore()

    # 2. Many random swaps: the incremental score must always match a full recomputation
    for _ in range(10000):
        blockIndex = generator.randrange(9)
        cells = sudoku.freeCells(blockIndex)
        if len(cells) >= 2:
            cellA, cellB = generator.sample(cells, 2)
            before = sudoku.score
            change = sudoku.swap(cellA, cellB)
            assert sudoku.score == before + change
            assert sudoku.score == sudoku.fullScore(), "incremental score is wrong"
    checkStateIsValid()

    # 3. Swapping the same pair twice must restore everything
    cellA, cellB = generator.sample(sudoku.freeCells(0), 2)
    before = sudoku.score
    gridBefore = [row[:] for row in sudoku.grid]
    sudoku.swap(cellA, cellB)
    sudoku.swap(cellA, cellB)
    assert sudoku.score == before and sudoku.grid == gridBefore

    print("all tests passed, final score:", sudoku.score)