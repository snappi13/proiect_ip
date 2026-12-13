import tkinter as tk
from generator import generate_level, LEVELS
from solver import bfs_with_order

CELL = 20

COLORS = {
    "wall": "#222222",
    "free": "#ffffff",
    "start": "#2ecc71",
    "exit": "#e74c3c",
    "path": "#3498db",     # drumul final - albastru
    "visited": "#f9e79f",  # celule explorate - galben deschis
}


class MazeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Solver")
        self.maze = None
        self.path = None
        self.order = None

        top = tk.Frame(root)
        top.pack(pady=6)

        tk.Label(top, text="Dificultate:").pack(side="left")
        self.level_var = tk.StringVar(value="usor")
        for level in LEVELS:
            tk.Radiobutton(top, text=level["name"], value=level["key"],
                           variable=self.level_var).pack(side="left")

        tk.Button(top, text="Generează", command=self.generate).pack(side="left", padx=6)
        tk.Button(top, text="Rezolvă", command=self.solve).pack(side="left")

        self.speed = tk.Scale(top, from_=1, to=100, orient="horizontal",
                              label="Viteză", showvalue=False, length=120)
        self.speed.set(70)
        self.speed.pack(side="left", padx=6)

        self.canvas = tk.Canvas(root, bg="white")
        self.canvas.pack(padx=6, pady=6)

        self.status = tk.Label(root, text="Apasă Generează")
        self.status.pack(pady=(0, 6))

    def generate(self):
        level = next(l for l in LEVELS if l["key"] == self.level_var.get())
        self.maze, _ = generate_level(level)
        self.path = None
        self.order = None
        self.draw()
        self.status.config(text=f"Nivel {level['name']}  ({self.maze.rows}x{self.maze.cols})")

    def solve(self):
        if self.maze is None:
            return
        self.path, self.order = bfs_with_order(self.maze)
        self.draw()                      # redesenăm labirintul curat
        self.status.config(text="Caut...")
        self.animate_visited(0)          # pornim animația explorării

    def current_delay(self):
        # slider spre dreapta = mai rapid = delay mic
        return 101 - self.speed.get()

    def animate_visited(self, i):
        if i >= len(self.order):         # am terminat de explorat
            self.animate_path(0)         # trecem la desenat drumul
            return
        cell = self.order[i]
        if cell != self.maze.start and cell != self.maze.exit:
            self.fill_cell(cell, COLORS["visited"])
        self.root.after(self.current_delay(), self.animate_visited, i + 1)

    def animate_path(self, i):
        if self.path is None:
            self.status.config(text="Nu există drum")
            return
        if i >= len(self.path):
            self.status.config(text=f"Drum găsit: {len(self.path)} pași")
            return
        cell = self.path[i]
        if cell != self.maze.start and cell != self.maze.exit:
            self.fill_cell(cell, COLORS["path"])
        self.root.after(self.current_delay(), self.animate_path, i + 1)

    def fill_cell(self, cell, color):
        r, c = cell
        x = c * CELL
        y = r * CELL
        self.canvas.create_rectangle(x, y, x + CELL, y + CELL,
                                     fill=color, outline="#dddddd")

    def draw(self):
        self.canvas.delete("all")
        maze = self.maze
        self.canvas.config(width=maze.cols * CELL, height=maze.rows * CELL)
        for r in range(maze.rows):
            for c in range(maze.cols):
                if (r, c) == maze.start:
                    color = COLORS["start"]
                elif (r, c) == maze.exit:
                    color = COLORS["exit"]
                elif maze.grid[r][c] == 1:
                    color = COLORS["wall"]
                else:
                    color = COLORS["free"]
                self.fill_cell((r, c), color)


if __name__ == "__main__":
    root = tk.Tk()
    app = MazeApp(root)
    root.mainloop()