import random

from maze import Maze

LEVELS = [
    {"key": "usor", "name": "Ușor", "rows": (9, 13), "cols": (11, 17), "exit_min": 0.3},
    {"key": "mediu", "name": "Mediu", "rows": (15, 21), "cols": (21, 29), "exit_min": 0.6},
    {"key": "greu", "name": "Greu", "rows": (25, 31), "cols": (31, 39), "exit_min": 0.85},
]

# Pași de câte 2: de la o celulă la celula vecină, peste peretele dintre ele
STEPS = [(-2, 0), (2, 0), (0, -2), (0, 2)]


def random_odd(low, high):
    """Un număr impar aleator între low și high (low trebuie să fie impar)."""
    return random.randrange(low, high + 1, 2)


def border_doors(rows, cols):
    """Locurile din peretele exterior unde se poate deschide o ușă, grupate pe laturi.
    Fiecare ușă e o pereche (ușa, celula din interior lipită de ea)."""
    return {
        "sus": [((0, c), (1, c)) for c in range(1, cols, 2)],
        "jos": [((rows - 1, c), (rows - 2, c)) for c in range(1, cols, 2)],
        "stânga": [((r, 0), (r, 1)) for r in range(1, rows, 2)],
        "dreapta": [((r, cols - 1), (r, cols - 2)) for r in range(1, rows, 2)],
    }


def generate(rows, cols, exit_min=0.5, order=None):
    """Construiește un labirint perfect (exact un drum între oricare două celule)
    prin DFS cu stivă. S și E sunt uși în peretele exterior (intrarea și ieșirea).
    Întoarce (maze, path), unde path e drumul de la S la E.
    Dacă primește lista `order`, pune în ea celulele prin care trece DFS-ul, în ordine,
    inclusiv întoarcerile din fundături (pentru animație)."""
    if order is None:
        order = []
    if rows < 5 or cols < 5 or rows % 2 == 0 or cols % 2 == 0:
        raise ValueError("Dimensiunile trebuie să fie numere impare, de cel puțin 5")

    maze = Maze()
    maze.rows = rows
    maze.cols = cols
    maze.grid = [[1] * cols for _ in range(rows)]  # perete de la inceput

    # Pornirea DFS de langa celula de langa S
    doors = border_doors(rows, cols)
    start_side = random.choice(list(doors))
    start_door, start = random.choice(doors[start_side])
    maze.grid[start_door[0]][start_door[1]] = 0
    maze.grid[start[0]][start[1]] = 0

    parent = {start: None}  
    depth = {start: 0}     
    stack = [start]
    order.append(start)

    while stack:
        r, c = stack[-1]

        # Vecinii la 2 pași care inca nu au fost parcursi
        neighbors = []
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 < nr < rows - 1 and 0 < nc < cols - 1 and maze.grid[nr][nc] == 1:
                neighbors.append((nr, nc))

        if neighbors:
            nr, nc = random.choice(neighbors)
            maze.grid[(r + nr) // 2][(c + nc) // 2] = 0  # spargem peretele dintre ele
            maze.grid[nr][nc] = 0
            parent[(nr, nc)] = (r, c)
            depth[(nr, nc)] = depth[(r, c)] + 1
            stack.append((nr, nc))
            order.append((nr, nc))
        else:
            stack.pop()  # ne întoarcem la celula anterioară
            if stack:
                order.append(stack[-1])

    # 
    exit_doors = [door for side, side_doors in doors.items() if side != start_side
                  for door in side_doors]
    max_depth = max(depth[inside] for _, inside in exit_doors)
    far_doors = [(door, inside) for door, inside in exit_doors
                 if depth[inside] > 0 and depth[inside] >= max_depth * exit_min]
    exit_door, exit_inside = random.choice(far_doors)
    maze.grid[exit_door[0]][exit_door[1]] = 0

    maze.start = start_door
    maze.exit = exit_door
    maze.validate()

    path = [start_door] + build_path(parent, exit_inside) + [exit_door]
    return maze, path


def build_path(parent, end):
    """Drumul de la S la `end`, cu tot cu pereții sparți dintre celule."""
    cells = []
    cell = end
    while cell is not None:
        cells.append(cell)
        cell = parent[cell]
    cells.reverse()

    path = [cells[0]]
    for (r1, c1), (r2, c2) in zip(cells, cells[1:]):
        path.append(((r1 + r2) // 2, (c1 + c2) // 2))
        path.append((r2, c2))
    return path


def generate_level(level, order=None):
    """Generează un labirint de mărime aleatoare pentru nivelul dat.
    `order` e la fel ca la generate."""
    rows = random_odd(*level["rows"])
    cols = random_odd(*level["cols"])
    return generate(rows, cols, level["exit_min"], order)
