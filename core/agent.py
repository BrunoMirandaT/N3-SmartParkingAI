import heapq
from dataclasses import dataclass, field
from typing import Optional


#  Tipos de célula do grid
CELL_EMPTY    = "empty"       # corredor livre
CELL_FREE     = "free"        # vaga disponível
CELL_OCCUPIED = "occupied"    # vaga ocupada
CELL_BLOCKED  = "blocked"     # obstáculo / parede
CELL_ENTRY    = "entry"       # ponto de entrada do veículo
CELL_PATH     = "path"        # célula do caminho calculado
CELL_VEHICLE  = "vehicle"     # posição atual do veículo


#  Nó interno do A*
@dataclass(order=True)
class _Node:
    f: float
    g: float              = field(compare=False)
    pos: tuple            = field(compare=False)
    parent: Optional[object] = field(default=None, compare=False)


#  Algoritmo A*
class AStarPathfinder:
    #Implementação do A* com heurística Manhattan.
    DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def __init__(self, grid: list[list[str]]):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows else 0

    # Heurística Manhattan
    def _h(self, a: tuple, b: tuple) -> float:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _is_walkable(self, r: int, c: int) -> bool:
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            return False
        return self.grid[r][c] != CELL_BLOCKED

    def find_path(self, start: tuple, goal: tuple) -> list[tuple]:
        open_heap = []
        open_set = {}
        closed_set = set()

        start_node = _Node(
            f=self._h(start, goal),
            g=0,
            pos=start
        )

        heapq.heappush(open_heap, start_node)
        open_set[start] = start_node

        while open_heap:
            current = heapq.heappop(open_heap)

            if current.pos in closed_set:
                continue

            closed_set.add(current.pos)

            if current.pos == goal:
                return self._reconstruct(current)

            r, c = current.pos

            for dr, dc in self.DIRECTIONS:
                nr, nc = r + dr, c + dc
                neighbor_pos = (nr, nc)

                if not (0 <= nr < self.rows and 0 <= nc < self.cols):
                    continue

                cell = self.grid[nr][nc]

                # somente corredores e entrada podem ser atravessados
                if neighbor_pos != goal and cell not in (
                    CELL_EMPTY,
                    CELL_ENTRY,
                ):
                    continue

                if neighbor_pos in closed_set:
                    continue

                g_new = current.g + 1
                f_new = g_new + self._h(neighbor_pos, goal)

                if (
                    neighbor_pos in open_set and
                    open_set[neighbor_pos].g <= g_new
                ):
                    continue

                node = _Node(
                    f=f_new,
                    g=g_new,
                    pos=neighbor_pos,
                    parent=current
                )

                heapq.heappush(open_heap, node)
                open_set[neighbor_pos] = node

        return []

    def _reconstruct(self, node: _Node) -> list[tuple]:
        path = []
        while node:
            path.append(node.pos)
            node = node.parent
        return list(reversed(path))


# Agente Inteligente Baseado em Objetivos
class ParkingAgent:
    # Agente que percebe o estado do estacionamento e decide qual vaga ocupar e qual caminho seguir.

    def __init__(self, grid: list[list[str]], entry: tuple):
        self.grid  = [row[:] for row in grid]   # cópia do grid
        self.entry = entry
        self.position = entry
        self.path: list[tuple] = []
        self.target: Optional[tuple] = None
        self.reached = False

    # Percepção 
    def perceive(self) -> dict:
        free_spots = [
            (r, c)
            for r, row in enumerate(self.grid)
            for c, cell in enumerate(row)
            if cell == CELL_FREE
        ]
        return {
            "position": self.position,
            "free_spots": free_spots,
            "grid": self.grid,
        }

    # Seleção de meta (vaga mais próxima)
    def select_goal(self, free_spots: list[tuple]) -> Optional[tuple]:
        if not free_spots:
            return None
        r, c = self.position
        return min(free_spots, key=lambda s: abs(s[0] - r) + abs(s[1] - c))

    # Planejamento (A*)
    def plan(self) -> bool:

        # Percebe o ambiente, escolhe a melhor vaga e calcula o caminho. Retorna True se um caminho válido foi encontrado.
        state = self.perceive()
        self.target = self.select_goal(state["free_spots"])
        if self.target is None:
            return False

        pf = AStarPathfinder(self.grid)
        self.path = pf.find_path(self.position, self.target)
        self.reached = False
        return len(self.path) > 0

    # Execução (passo a passo)
    def step(self) -> Optional[tuple]:
        
        # Move o agente um passo ao longo do caminho. Retorna a nova posição ou None se já chegou / sem caminho.
        if self.reached or len(self.path) < 2:
            return None

        self.path.pop(0) # remove posição atual
        self.position = self.path[0]

        if self.position == self.target:
            self.reached = True
            # marca vaga como ocupada
            r, c = self.target
            self.grid[r][c] = CELL_OCCUPIED

        return self.position

    # Reiniciar agente
    def reset(self, entry: Optional[tuple] = None):
        if entry:
            self.entry = entry
        self.position = self.entry
        self.path = []
        self.target = None
        self.reached = False
