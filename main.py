from maze import Maze

def main():
    maze = Maze()
    maze.load("mazes/example2.txt")
    maze.validate()
    print(maze)
    print("Start:", maze.start)
    print("Exit:", maze.exit)

if __name__ == "__main__":
    main()