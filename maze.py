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
