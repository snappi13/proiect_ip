# Cum se desenează labirintul pe ecran 
SCREEN = {
    "wall": "██",   # ██
    "free": "  ",
    "start": "S ",
    "exit": "E ",
    "path": "░░",   # ░░
}

# Cum se scrie labirintul în fișierele .txt
FILE = {
    "wall": "#",
    "free": ".",
    "start": "S",
    "exit": "E",
}


class Maze:
    """Labirintul e o matrice: 1 = perete, 0 = drum liber.
    S și E nu stau în matrice, ci separat, ca poziții (rând, coloană)."""

    def __init__(self):
        self.rows = 0
        self.cols = 0
        self.grid = []
        self.start = None
        self.exit = None

    def in_bounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_wall(self, r, c):
        return self.grid[r][c] == 1

    def on_border(self, r, c):
        return r == 0 or c == 0 or r == self.rows - 1 or c == self.cols - 1

    def validate(self):
        if len(self.grid) != self.rows:
            raise ValueError("Numărul de rânduri nu corespunde dimensiunii declarate")
        for row in self.grid:
            if len(row) != self.cols:
                raise ValueError("Grila nu e dreptunghiulară")
            for value in row:
                if value not in (0, 1):
                    raise ValueError("Matricea poate conține doar 0 și 1")

        if self.start is None:
            raise ValueError("Lipsește S")
        if self.exit is None:
            raise ValueError("Lipsește E")
        for name, (r, c) in (("S", self.start), ("E", self.exit)):
            if not self.in_bounds(r, c) or self.is_wall(r, c):
                raise ValueError(name + " trebuie să fie pe o celulă liberă din labirint")
            if not self.on_border(r, c):
                raise ValueError(name + " trebuie să fie pe marginea labirintului (intrare / ieșire)")
        if self.start == self.exit:
            raise ValueError("S și E nu pot fi în aceeași poziție")
        return True

    def load(self, path):
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if len(lines) == 0:
            raise ValueError("Fișierul e gol")

        first = lines[0].split()
        if len(first) != 2:
            raise ValueError("Prima linie trebuie să aibă exact 2 numere: rânduri și coloane")
        try:
            rows = int(first[0])
            cols = int(first[1])
        except ValueError:
            raise ValueError("Rândurile și coloanele trebuie să fie numere întregi")
        if rows <= 0 or cols <= 0:
            raise ValueError("Rândurile și coloanele trebuie să fie mai mari ca 0")

        if len(lines) < rows + 1:
            raise ValueError("Fișierul are mai puține rânduri decât s-a declarat")

        # Transformăm simbolurile din fișier în matrice 0/1 și ținem minte S și E
        grid = []
        starts = []
        exits = []
        for r in range(rows):
            line = lines[r + 1].rstrip("\n")
            if len(line) != cols:
                raise ValueError(f"Rândul {r + 1} al labirintului are {len(line)} caractere, nu {cols}")
            row = []
            for c, symbol in enumerate(line):
                if symbol == FILE["wall"]:
                    row.append(1)
                elif symbol == FILE["free"]:
                    row.append(0)
                elif symbol == FILE["start"]:
                    row.append(0)
                    starts.append((r, c))
                elif symbol == FILE["exit"]:
                    row.append(0)
                    exits.append((r, c))
                else:
                    raise ValueError(f"Simbol necunoscut '{symbol}' pe rândul {r + 1} al labirintului")
            grid.append(row)

        if len(starts) != 1:
            raise ValueError("Trebuie exact un S")
        if len(exits) != 1:
            raise ValueError("Trebuie exact un E")

        # Abia acum, când totul e citit corect, modificăm obiectul
        self.rows = rows
        self.cols = cols
        self.grid = grid
        self.start = starts[0]
        self.exit = exits[0]
        self.validate()

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{self.rows} {self.cols}\n")
            f.write(self.draw(FILE) + "\n")

    def draw(self, symbols, path=()):
        """Transformă matricea în text, folosind simbolurile date.
        Pozițiile din `path` (dacă e dat) se desenează cu symbols["path"]."""
        on_path = set(path)
        lines = []
        for r in range(self.rows):
            line = ""
            for c in range(self.cols):
                if (r, c) == self.start:
                    line += symbols["start"]
                elif (r, c) == self.exit:
                    line += symbols["exit"]
                elif self.grid[r][c] == 1:
                    line += symbols["wall"]
                elif (r, c) in on_path:
                    line += symbols["path"]
                else:
                    line += symbols["free"]
            lines.append(line)
        return "\n".join(lines)

    def __str__(self):
        return self.draw(SCREEN)
