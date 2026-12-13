from maze import SCREEN
from generator import generate_level, LEVELS
from solver import solve_bfs


def main():
    print("Alege dificultatea:")
    print("  1 = ușor")
    print("  2 = mediu")
    print("  3 = greu")
    alegere = input("Opțiunea ta (1-3): ")

    if alegere not in ("1", "2", "3"):
        print("Opțiune invalidă, folosesc ușor.")
        alegere = "1"

    level = LEVELS[int(alegere) - 1]
    maze, _ = generate_level(level)

    path = solve_bfs(maze)
    if path is None:
        print("Nu există drum.")
    else:
        print(f"\nNivel: {level['name']}  ({maze.rows}x{maze.cols})")
        print(maze.draw(SCREEN, path=path))
        print("Lungimea drumului:", len(path), "pași")


if __name__ == "__main__":
    main()