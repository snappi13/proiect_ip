import os
from datetime import datetime

from generator import LEVELS, generate_level
from maze import SCREEN, Maze

MAZES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mazes")


def ask(prompt):
    return input(prompt).strip()


def show(maze, path=()):
    print()
    print(maze.draw(SCREEN, path))
    print(f"Mărime: {maze.rows}x{maze.cols}   Start: {maze.start}   Ieșire: {maze.exit}")
    if path:
        print(f"Lungimea drumului: {len(path) - 1} pași")


def save(maze, level):
    os.makedirs(MAZES_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(MAZES_DIR, f"{level['key']}_{stamp}.txt")
    maze.save(path)
    print("Salvat în", os.path.relpath(path))


def play_level(level):
    maze, path = generate_level(level)
    show(maze)

    while True:
        print()
        print("1. Arată drumul")
        print("2. Salvează în fișier")
        print("3. Labirint nou (același nivel)")
        print("0. Înapoi la meniu")
        choice = ask("Alege: ")

        if choice == "1":
            show(maze, path)
        elif choice == "2":
            save(maze, level)
        elif choice == "3":
            maze, path = generate_level(level)
            show(maze)
        elif choice == "0":
            return
        else:
            print("Opțiune invalidă")


def load_from_file():
    files = sorted(name for name in os.listdir(MAZES_DIR) if name.endswith(".txt"))
    if not files:
        print("Nu există labirinturi în mazes/")
        return

    print()
    for i, name in enumerate(files, 1):
        print(f"{i}. {name}")
    choice = ask("Alege fișierul (Enter = înapoi): ")
    if choice == "":
        return
    if not choice.isdigit() or not 1 <= int(choice) <= len(files):
        print("Opțiune invalidă")
        return

    maze = Maze()
    try:
        maze.load(os.path.join(MAZES_DIR, files[int(choice) - 1]))
    except (ValueError, OSError) as error:
        print("Eroare:", error)
        return
    show(maze)


def main():
    while True:
        print()
        print("=== Generator de labirint ===")
        for i, level in enumerate(LEVELS, 1):
            print(f"{i}. {level['name']}")
        load_option = len(LEVELS) + 1
        print(f"{load_option}. Încarcă din fișier")
        print("0. Ieșire")
        choice = ask("Alege nivelul: ")

        if choice == "0":
            return
        if choice == str(load_option):
            load_from_file()
        elif choice.isdigit() and 1 <= int(choice) <= len(LEVELS):
            play_level(LEVELS[int(choice) - 1])
        else:
            print("Opțiune invalidă")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
