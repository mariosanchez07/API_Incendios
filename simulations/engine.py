# simulations/engine.py

import random


# --- Estados ---
EMPTY = 0
TREE = 1
FIRE = 2


def create_grid(size: int, tree_prob: float = 0.6) -> list[list[int]]:
    """
    Crea una cuadrícula NxN con árboles distribuidos aleatoriamente.
    """
    return [
        [TREE if random.random() < tree_prob else EMPTY for _ in range(size)]
        for _ in range(size)
    ]


def get_neighbors(grid: list[list[int]], row: int, col: int) -> list[int]:
    """
    Devuelve los valores de los 4 vecinos ortogonales (arriba, abajo, izquierda, derecha).
    Ignora los bordes fuera de la cuadrícula.
    """
    size = len(grid)
    neighbors = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        r, c = row + dr, col + dc
        if 0 <= r < size and 0 <= c < size:
            neighbors.append(grid[r][c])
    return neighbors


def step(grid: list[list[int]], p: float, f: float) -> list[list[int]]:
    """
    Aplica un paso del modelo Drossel-Schwabl y devuelve la nueva cuadrícula.

    Reglas:
        - FIRE  → EMPTY
        - EMPTY → TREE con probabilidad p
        - TREE con vecino en FIRE → FIRE
        - TREE sin vecino en FIRE → FIRE con probabilidad f
    """
    size = len(grid)
    new_grid = [[EMPTY] * size for _ in range(size)]

    for row in range(size):
        for col in range(size):
            cell = grid[row][col]

            if cell == FIRE:
                new_grid[row][col] = EMPTY

            elif cell == EMPTY:
                new_grid[row][col] = TREE if random.random() < p else EMPTY

            elif cell == TREE:
                neighbors = get_neighbors(grid, row, col)
                if FIRE in neighbors:
                    new_grid[row][col] = FIRE
                elif random.random() < f:
                    new_grid[row][col] = FIRE
                else:
                    new_grid[row][col] = TREE

    return new_grid


def run_steps(grid: list[list[int]], p: float, f: float, n: int) -> list[list[int]]:
    """
    Ejecuta N pasos consecutivos y devuelve la cuadrícula final.
    """
    for _ in range(n):
        grid = step(grid, p, f)
    return grid


def compute_histogram(grid: list[list[int]]) -> dict:
    """
    Cuenta cuántas celdas hay de cada estado.
    Devuelve: {"0": n_empty, "1": n_trees, "2": n_fire}
    """
    counts = {str(EMPTY): 0, str(TREE): 0, str(FIRE): 0}
    for row in grid:
        for cell in row:
            counts[str(cell)] += 1
    return counts