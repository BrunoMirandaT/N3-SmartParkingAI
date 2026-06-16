from core.agent import (
    CELL_EMPTY, CELL_FREE, CELL_OCCUPIED,
    CELL_BLOCKED, CELL_ENTRY
)


# Layout padrão do mapa
_DEFAULT_LAYOUT = [
    # 0    1    2    3    4    5    6    7    8    9   10   11   12   13    14   15
    ["#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#"],  # 0
    ["#", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "#"],  # 1  corredor  
    ["#", ".", "F", "F", "F", "F", ".", ".", "F", "F", "F", "F", "F", "F", ".", "#"],  # 2
    ["#", ".", "F", "F", "F", "F", ".", ".", "F", "F", "F", "F", "F", "F", ".", "#"],  # 3
    ["#", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "#"],  # 4  corredor
    ["#", ".", "F", "F", "F", "F", ".", ".", "F", "F", "F", "F", "F", "F", ".", "#"],  # 5
    ["#", ".", "F", "F", "F", "F", ".", ".", "F", "F", "F", "F", "F", "F", ".", "#"],  # 6
    ["#", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "#"],  # 7  corredor
    ["#", ".", "F", "F", "F", "F", ".", ".", "F", "F", "F", "F", "F", "F", ".", "#"],  # 8
    ["#", ".", "F", "F", "F", "F", ".", ".", "F", "F", "F", "F", "F", "F", ".", "#"],  # 9
    ["#", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "#"],  # 10 corredor
    ["#", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "E"],  # 11 entrada
    ["#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#", "#"],  # 12
]

_SYMBOL_MAP = {
    "#": CELL_BLOCKED,
    "F": CELL_FREE,
    "O": CELL_OCCUPIED,
    ".": CELL_EMPTY,
    "E": CELL_ENTRY,
}

def toggle_spot(self, row: int, col: int):
    cell = self.grid[row][col]

    if cell == CELL_FREE:
        self.grid[row][col] = CELL_OCCUPIED

    elif cell == CELL_OCCUPIED:
        self.grid[row][col] = CELL_FREE

    else:
        return


class ParkingMap:

    # Gerencia o estado do grid do estacionamento.
    def __init__(self, layout: list[list[str]] | None = None):
        raw = layout or _DEFAULT_LAYOUT
        self.rows = len(raw)
        self.cols = len(raw[0])
        self.grid: list[list[str]] = [
            [_SYMBOL_MAP.get(cell, CELL_EMPTY) for cell in row]
            for row in raw
        ]
        self._original: list[list[str]] = [
            [_SYMBOL_MAP.get(cell, CELL_EMPTY) for cell in row]
            for row in raw
        ]
        self.entry = self._find_entry()

    def _find_entry(self) -> tuple:
        for r, row in enumerate(self.grid):
            for c, cell in enumerate(row):
                if cell == CELL_ENTRY:
                    return (r, c)
        # fallback: primeira célula caminhável
        for r, row in enumerate(self.grid):
            for c, cell in enumerate(row):
                if cell != CELL_BLOCKED:
                    return (r, c)
        return (0, 0)

    def reset(self):
        """Restaura o mapa ao estado original."""
        self.grid = [row[:] for row in self._original]

    def set_cell(self, r: int, c: int, state: str):
        self.grid[r][c] = state

    def get_cell(self, r: int, c: int) -> str:
        return self.grid[r][c]

    def count_free(self) -> int:
        return sum(
            1 for row in self.grid for cell in row if cell == CELL_FREE
        )

    def count_occupied(self) -> int:
        return sum(
            1 for row in self.grid for cell in row if cell == CELL_OCCUPIED
        )

    def total_spots(self) -> int:
        return self.count_free() + self.count_occupied()
