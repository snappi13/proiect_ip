class Maze:


    def __init__(self):
        self.rows = 0
        self.cols = 0
        self.grid = []
        self.start = None
        self.exit = None


    def validate(self):
        for row in self.grid:
            if len(row) != self.cols:
                raise ValueError("Grila nu e dreptunghiulară")

        s_count = 0
        e_count = 0
        for row in self.grid:
            for c in row:
                if c == "S":
                    s_count += 1
                if c == "E":
                    e_count += 1
        if s_count != 1:
          raise ValueError("Trebuie exact un S")
        if e_count != 1:
            raise ValueError("Trebuie exact un E")
        return True

    def in_bounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_wall(self, r, c):
        return self.grid[r][c] == "#"

    def load(self, path):
        with open(path, "r") as f:
            lines = f.readlines()

        if len(lines) == 0:
            raise ValueError("Fișierul e gol")

        first = lines[0].split()
        if len(first) != 2:
            raise ValueError("Prima linie trebuie să aibă exact 2 numere: rânduri și coloane")

        try:
            self.rows = int(first[0])
            self.cols = int(first[1])
        except ValueError:
            raise ValueError("Rândurile și coloanele trebuie să fie numere întregi")

        if len(lines) < self.rows + 1:
            raise ValueError("Fișierul are mai puține rânduri decât s-a declarat")

        self.grid = []
        for i in range(1, self.rows + 1):
            line = lines[i].rstrip("\n")
            self.grid.append(list(line))

        self.start = None
        self.exit = None
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == "S":
                    self.start = (r, c)
                elif self.grid[r][c] == "E":
                    self.exit = (r, c)

    def __str__(self):
        lines = []
        for row in self.grid:
            lines.append("".join(row))
        return "\n".join(lines)