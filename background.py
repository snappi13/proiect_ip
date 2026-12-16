"""Fundalul animat al meniului: bucăți de labirint desenate vectorial, lipite de colțuri.

Totul e măsurat în celule (coloană, rând), nu în pixeli, deci desenul se
redimensionează odată cu fereastra fără să-și piardă claritatea."""
import time

# Câte celule încap în fereastra de start, pe lățime și pe înălțime
COLS = 36
ROWS = 20.25

FRAME_MS = 25            # pauza dintre două cadre
LINE_WIDTH = 0.18        # grosimea liniei roșii, în celule
DOT_RADIUS = 0.28        # raza punctelor roșii, în celule

# Bucățile pline (pereții). Colțul de care sunt lipite, mărimea lor și conturul.
BLOCKS = {
    "stânga-sus": {"size": (12, 13),
                   "outline": [(0, 0), (12, 0), (12, 5), (5, 5), (5, 13), (0, 13)]},
    "dreapta-sus": {"size": (12, 9),
                    "outline": [(0, 0), (12, 0), (12, 9), (7, 9), (7, 5), (0, 5)]},
    "dreapta-jos": {"size": (7, 7),
                    "outline": [(0, 0), (7, 0), (7, 7), (0, 7)]},
}

# Culoarele săpate în bucățile de mai sus, date prin celulele în care cotesc.
#   tunnels - culoarele (primul e cel principal, restul sunt fundături)
#   line    - traseul liniei roșii
#   dots    - colțurile traseului pe care apare un punct
#   delay   - după câte secunde pornește prima dată
#   hold    - cât rămâne desenat traseul; diferă, ca să nu se miște toate deodată
# Un capăt cu .1 sau în afara bucății înseamnă că acel culoar e deschis în acea parte.
ROUTES = [
    {"block": "dreapta-sus", "delay": 0.2, "hold": 6.0,
     "tunnels": [[(1, -1), (1, 3), (3, 3), (3, 1), (10, 1), (10, 7), (8, 7), (8, 3), (5, 3), (5, 4.1)]],
     "line": [(1, 1), (1, 3), (3, 3), (3, 1), (10, 1), (10, 7), (8, 7), (8, 3), (5, 3), (5, 4.4)],
     "dots": [(1, 1), (8, 7), (8, 3)]},
    {"block": "stânga-sus", "delay": 0.7, "hold": 4.0,
     "tunnels": [[(10, -1), (10, 3), (8, 3), (8, 1), (1, 1), (1, 5), (3, 5), (3, 3), (6, 3)]],
     "line": [(10, 1), (10, 3), (8, 3), (8, 1), (1, 1), (1, 5), (3, 5), (3, 3), (6, 3)],
     "dots": [(10, 1), (1, 5), (6, 3)]},
    {"block": "dreapta-jos", "delay": 1.2, "hold": 5.0,
     "tunnels": [[(3, -0.1), (3, 3), (5, 3), (5, 5), (3, 5), (3, 7)],
                 [(3, 1), (1, 1)], [(5, 3), (5, 1)], [(3, 3), (1, 3), (1, 5)]],
     "line": [(1, 1), (3, 1), (3, 3), (5, 3), (5, 5), (3, 5), (3, 7)],
     "dots": [(1, 1), (3, 3), (5, 5)]},
    {"block": "stânga-sus", "delay": 1.7, "hold": 3.0,
     "tunnels": [[(4.1, 7), (3, 7), (3, 11), (1, 11), (1, 7), (-1, 7)]],
     "line": [(3, 8), (3, 11), (1, 11), (1, 7), (-1, 7)],
     "dots": [(3, 8), (1, 11)]},
]

# Etapele animației, în secunde: se sapă culoarul, se trage linia, stă (hold),
# se șterge linia, pauză, culoarul se umple la loc, pauză, apoi de la capăt.
DIG, DRAW, ERASE, REST, FILL, SOLID = 1.8, 2.6, 1.4, 0.8, 1.5, 0.4


def ease(x):
    """Pornire și oprire lină în loc de viteză constantă (x între 0 și 1)."""
    return x * x * (3 - 2 * x)


def state_at(t, hold):
    """Ce se vede la secunda t. Întoarce două intervale de fracții (între 0 și 1):
    (de unde, până unde) e săpat culoarul și (de unde, până unde) e trasă linia."""
    if t < 0:
        return (0, 0), (0, 0)
    t %= DIG + DRAW + hold + ERASE + REST + FILL + SOLID
    if t < DIG:
        return (0, ease(t / DIG)), (0, 0)
    t -= DIG
    if t < DRAW:
        return (0, 1), (0, ease(t / DRAW))
    t -= DRAW
    if t < hold:
        return (0, 1), (0, 1)
    t -= hold
    if t < ERASE:
        return (0, 1), (ease(t / ERASE), 1)
    t -= ERASE
    if t < REST:
        return (0, 1), (0, 0)
    t -= REST
    if t < FILL:
        return (ease(t / FILL), 1), (0, 0)
    return (0, 0), (0, 0)


def route_length(points):
    """Lungimea traseului. Segmentele sunt doar orizontale sau verticale."""
    return sum(abs(x2 - x1) + abs(y2 - y1) for (x1, y1), (x2, y2) in zip(points, points[1:]))


def cut(points, start, end):
    """Bucata de traseu dintre fracțiile start și end din lungimea lui."""
    total = route_length(points)
    start, end = start * total, end * total
    result = []
    done = 0    # cât am parcurs până la segmentul curent
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = abs(x2 - x1) + abs(y2 - y1)
        if done < end and done + length > start:
            a = max(0, (start - done) / length)
            b = min(1, (end - done) / length)
            if not result:
                result.append((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a))
            result.append((x1 + (x2 - x1) * b, y1 + (y2 - y1) * b))
        done += length
    return result


class Background:
    def __init__(self, canvas, theme):
        self.canvas = canvas
        self.unit = 1        # câți pixeli are o celulă
        self.corners = {}    # unde e colțul din stânga-sus al fiecărei bucăți, în pixeli
        self.start_time = time.monotonic()
        self.job = None
        self.drawn = [None] * len(ROUTES)    # ce e desenat acum din fiecare traseu

        self.blocks = {name: canvas.create_polygon(0, 0, 0, 0, 0, 0, outline="")
                       for name in BLOCKS}
        self.tunnels = [[canvas.create_line(0, 0, 0, 0, capstyle="projecting", joinstyle="miter")
                         for _ in route["tunnels"]] for route in ROUTES]
        self.lines = [canvas.create_line(0, 0, 0, 0, capstyle="round", joinstyle="round")
                      for _ in ROUTES]
        self.dots = [[canvas.create_oval(0, 0, 0, 0, outline="") for _ in route["dots"]]
                     for route in ROUTES]
        self.set_theme(theme)

    def set_theme(self, theme):
        self.canvas.config(bg=theme["bg"])
        for item in self.blocks.values():
            self.canvas.itemconfig(item, fill=theme["block"])
        for items in self.tunnels:
            for item in items:
                self.canvas.itemconfig(item, fill=theme["bg"])
        for item in self.lines:
            self.canvas.itemconfig(item, fill=theme["accent"])
        for items in self.dots:
            for item in items:
                self.canvas.itemconfig(item, fill=theme["accent"])

    def resize(self, width, height):
        self.unit = min(width / COLS, height / ROWS)
        for name, block in BLOCKS.items():
            cols, rows = block["size"]
            x = 0 if name.startswith("stânga") else width - cols * self.unit
            y = 0 if name.endswith("sus") else height - rows * self.unit
            self.corners[name] = (x, y)
            self.canvas.coords(self.blocks[name],
                               *[v for c, r in block["outline"]
                                 for v in (x + c * self.unit, y + r * self.unit)])
        for items in self.tunnels:
            for item in items:
                self.canvas.itemconfig(item, width=self.unit)
        for item in self.lines:
            self.canvas.itemconfig(item, width=self.unit * LINE_WIDTH)
        self.drawn = [None] * len(ROUTES)    # mărime nouă, deci redesenăm tot
        self.draw(time.monotonic() - self.start_time)

    def start(self):
        self.draw(time.monotonic() - self.start_time)
        self.job = self.canvas.after(FRAME_MS, self.start)

    def stop(self):
        if self.job is not None:
            self.canvas.after_cancel(self.job)
            self.job = None

    def draw(self, t):
        """Desenează cadrul de la secunda t."""
        if not self.corners:      # fereastra nu are încă o mărime
            return
        for i, route in enumerate(ROUTES):
            dug, line = state_at(t - route["delay"], route["hold"])
            if self.drawn[i] == (dug, line):    # nu s-a schimbat nimic de la cadrul trecut
                continue
            self.drawn[i] = (dug, line)
            for item, points in zip(self.tunnels[i], route["tunnels"]):
                self.draw_route(item, route["block"], cut(points, *dug))
            self.draw_route(self.lines[i], route["block"], cut(route["line"], *line))
            for item, dot in zip(self.dots[i], route["dots"]):
                self.draw_dot(item, route, dot, *line)

    def center(self, block, cell):
        """Centrul unei celule dintr-o bucată, în pixeli."""
        x, y = self.corners[block]
        return x + (cell[0] + 0.5) * self.unit, y + (cell[1] + 0.5) * self.unit

    def draw_route(self, item, block, points):
        if len(points) < 2:
            self.canvas.itemconfig(item, state="hidden")
            return
        self.canvas.coords(item, *[v for point in points for v in self.center(block, point)])
        self.canvas.itemconfig(item, state="normal")

    def draw_dot(self, item, route, dot, start, end):
        points = route["line"]
        total = route_length(points)
        position = route_length(points[:points.index(dot) + 1])   # la ce distanță e pe traseu
        passed = end * total - position      # cu cât a trecut linia de punct
        if end == 0 or passed < 0 or (start > 0 and start * total > position):
            self.canvas.itemconfig(item, state="hidden")
            return
        # punctul crește după ce trece linia de el; la capăt linia nu mai are unde trece
        radius = DOT_RADIUS * self.unit * (1 if end == 1 else min(1, 0.4 + passed))
        x, y = self.center(route["block"], dot)
        self.canvas.coords(item, x - radius, y - radius, x + radius, y + radius)
        self.canvas.itemconfig(item, state="normal")
