from collections import deque


def solve_bfs(maze):
    start = maze.start
    end = maze.exit
    queue = deque([start])
    came_from = {start: None}

    while queue:
        current = queue.popleft()
        if current == end:
            break
        r, c = current
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            next_r = r + dr
            next_c = c + dc
            neighbor = (next_r, next_c)
            if maze.in_bounds(next_r, next_c) and not maze.is_wall(next_r, next_c) and neighbor not in came_from:
                came_from[neighbor] = current
                queue.append(neighbor)

    if end not in came_from:
        return None

    path = []
    node = end
    while node is not None:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path


def bfs_with_order(maze):
    """Ca solve_bfs, dar întoarce și ordinea în care au fost vizitate celulele.
    Întoarce (path, order). path poate fi None dacă nu există drum."""
    start = maze.start
    end = maze.exit
    queue = deque([start])
    came_from = {start: None}
    order = [start]                      # ordinea în care descoperim celulele

    while queue:
        current = queue.popleft()
        if current == end:
            break
        r, c = current
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            next_r = r + dr
            next_c = c + dc
            neighbor = (next_r, next_c)
            if maze.in_bounds(next_r, next_c) and not maze.is_wall(next_r, next_c) and neighbor not in came_from:
                came_from[neighbor] = current
                queue.append(neighbor)
                order.append(neighbor)   # singura linie nouă față de solve_bfs

    if end not in came_from:
        return None, order

    path = []
    node = end
    while node is not None:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path, order