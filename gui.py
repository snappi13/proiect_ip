import tkinter as tk
from tkinter import font

from background import Background
from generator import generate_level, LEVELS
from solver import bfs_with_order
from theme import THEMES, font_family

START_WIDTH = 1120
START_HEIGHT = 630

MAX_CELL = 40        # cea mai mare celulă de labirint, în pixeli
MARGIN = 12          # spațiul din jurul labirintului
TOOLBAR_HEIGHT = 64

LEVEL_LABELS = {"usor": "EASY", "mediu": "MEDIUM", "greu": "HARD"}


class Settings:
    """Ce se alege din meniul SETTINGS. Se păstrează cât timp aplicația e deschisă."""

    def __init__(self):
        self.theme = "white"
        self.level = "usor"
        self.speed = 70            # 1 = lent, 100 = rapid
        self.show_solving = True   # False = drumul apare direct, fără animație

    def colors(self):
        return THEMES[self.theme]


class TextButton:
    """Text de forma [GAME] pe un canvas. Se face roșu când mouse-ul e pe el."""

    def __init__(self, canvas, x, y, text, size, colors, command, brackets=True, accent=False):
        self.canvas = canvas
        self.colors = colors
        self.command = command
        self.accent = accent       # True = mereu roșu (opțiunea aleasă)
        self.enabled = True
        self.hover = False
        self.item = canvas.create_text(x, y, text=f"[{text}]" if brackets else text,
                                       font=(font_family(), -round(size)), tags="page")
        canvas.tag_bind(self.item, "<Enter>", lambda event: self.set_hover(True))
        canvas.tag_bind(self.item, "<Leave>", lambda event: self.set_hover(False))
        canvas.tag_bind(self.item, "<Button-1>", lambda event: self.click())
        self.refresh()

    def set_hover(self, hover):
        self.hover = hover
        self.refresh()

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.refresh()

    def refresh(self):
        if not self.enabled:
            color = self.colors["muted"]
        elif self.hover or self.accent:
            color = self.colors["accent"]
        else:
            color = self.colors["text"]
        self.canvas.itemconfig(self.item, fill=color)
        if self.hover:
            self.canvas.config(cursor="hand2" if self.enabled else "")
        else:
            self.canvas.config(cursor="")

    def click(self):
        if self.enabled:
            self.command()


class Slider:
    """Linie cu un punct roșu care se trage cu mouse-ul, pentru valori între 1 și 100."""

    def __init__(self, canvas, x, y, width, unit, colors, value, on_change):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.width = width
        self.radius = unit * 0.32
        self.on_change = on_change

        thickness = unit * 0.18
        # dreptunghi invizibil, ca să se poată apăsa și puțin pe lângă linie
        area = canvas.create_rectangle(x - unit / 2, y - unit / 2, x + width + unit / 2, y + unit / 2,
                                       fill=colors["bg"], outline="", tags=("page", "slider"))
        canvas.create_line(x, y, x + width, y, width=thickness, capstyle="round",
                           fill=colors["block"], tags=("page", "slider"))
        self.line = canvas.create_line(x, y, x, y, width=thickness, capstyle="round",
                                       fill=colors["accent"], tags=("page", "slider"))
        self.knob = canvas.create_oval(0, 0, 0, 0, fill=colors["accent"], outline="",
                                       tags=("page", "slider"))
        canvas.tag_bind("slider", "<Button-1>", self.drag)
        canvas.tag_bind("slider", "<B1-Motion>", self.drag)
        canvas.tag_bind("slider", "<Enter>", lambda event: canvas.config(cursor="hand2"))
        canvas.tag_bind("slider", "<Leave>", lambda event: canvas.config(cursor=""))
        self.show(value)

    def show(self, value):
        x = self.x + self.width * (value - 1) / 99
        self.canvas.coords(self.line, self.x, self.y, x, self.y)
        self.canvas.coords(self.knob, x - self.radius, self.y - self.radius,
                           x + self.radius, self.y + self.radius)

    def drag(self, event):
        part = min(1, max(0, (event.x - self.x) / self.width))
        value = round(1 + 99 * part)
        self.show(value)
        self.on_change(value)


class MenuScreen:
    """Ecranul de start, cu două pagini: meniul principal și setările."""

    def __init__(self, root, settings, on_game, on_exit):
        self.settings = settings
        self.on_game = on_game
        self.on_exit = on_exit
        self.canvas = tk.Canvas(root, width=START_WIDTH, height=START_HEIGHT,
                                highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.width = START_WIDTH
        self.height = START_HEIGHT
        self.background = Background(self.canvas, settings.colors())
        self.draw_page = self.draw_main
        self.canvas.bind("<Configure>", self.resize)
        self.background.start()

    def close(self):
        self.background.stop()
        self.canvas.destroy()

    def resize(self, event):
        self.width = event.width
        self.height = event.height
        self.background.resize(event.width, event.height)
        self.refresh()

    def refresh(self):
        self.canvas.delete("page")
        self.canvas.config(cursor="")
        self.draw_page()

    def open_page(self, draw_page):
        self.draw_page = draw_page
        self.refresh()

    def change(self, name, value):
        """Schimbă o setare și redesenează pagina."""
        setattr(self.settings, name, value)
        self.background.set_theme(self.settings.colors())
        self.refresh()

    def draw_main(self):
        unit = self.background.unit
        buttons = [("GAME", self.on_game),
                   ("SETTINGS", lambda: self.open_page(self.draw_settings)),
                   ("EXIT", self.on_exit)]
        for i, (text, command) in enumerate(buttons):
            TextButton(self.canvas, self.width / 2, self.height / 2 + (i - 1) * 2.8 * unit,
                       text, 2.2 * unit, self.settings.colors(), command)

    def draw_settings(self):
        unit = self.background.unit
        middle = self.height / 2
        self.draw_options(middle - 3.6 * unit, "THEME", "theme",
                          [("WHITE", "white"), ("DARK", "dark")])
        self.draw_options(middle - 1.6 * unit, "MODE", "level",
                          [(LEVEL_LABELS[level["key"]], level["key"]) for level in LEVELS])
        self.draw_options(middle + 0.4 * unit, "SHOW SOLVING", "show_solving",
                          [("ON", True), ("OFF", False)])
        self.draw_label(middle + 2.4 * unit, "SPEED")
        Slider(self.canvas, self.width / 2 - 0.8 * unit, middle + 2.4 * unit, 10 * unit, unit,
               self.settings.colors(), self.settings.speed,
               lambda value: setattr(self.settings, "speed", value))
        TextButton(self.canvas, self.width / 2, middle + 6 * unit, "BACK", 1.5 * unit,
                   self.settings.colors(), lambda: self.open_page(self.draw_main))

    def draw_label(self, y, text):
        unit = self.background.unit
        self.canvas.create_text(self.width / 2 - 10 * unit, y, text=text, anchor="w", tags="page",
                                font=(font_family(), -round(1.1 * unit)),
                                fill=self.settings.colors()["text"])

    def draw_options(self, y, label, name, options):
        """Un rând de setări: numele și variantele. Cea aleasă e roșie, între paranteze."""
        self.draw_label(y, label)
        unit = self.background.unit
        size = 1.1 * unit
        text_font = font.Font(family=font_family(), size=-round(size))
        x = self.width / 2 - 1.2 * unit
        for text, value in options:
            width = text_font.measure(f"[{text}]")
            chosen = getattr(self.settings, name) == value
            TextButton(self.canvas, x + width / 2, y, text, size, self.settings.colors(),
                       lambda value=value: self.change(name, value),
                       brackets=chosen, accent=chosen)
            x += width + 0.5 * unit


class MazeApp:
    """Ecranul de joc: generează un labirint și arată cum îl rezolvă BFS-ul."""

    def __init__(self, root, settings, on_menu):
        self.root = root
        self.settings = settings
        self.colors = settings.colors()
        self.maze = None
        self.path = None
        self.order = None
        self.cell = MAX_CELL
        self.gen_order = []      # celulele prin care trece DFS-ul la generare
        self.opened = set()      # celulele deja săpate în animația de generare
        self.job = None          # următorul pas de animație programat cu after

        self.frame = tk.Frame(root, bg=self.colors["bg"])
        self.frame.pack(fill="both", expand=True)

        self.toolbar = tk.Canvas(self.frame, height=TOOLBAR_HEIGHT, bg=self.colors["bg"],
                                 highlightthickness=0)
        self.toolbar.pack(fill="x")
        self.toolbar_center = 0
        self.add_button(-141, "GENERATE", self.generate)
        self.solve_button = self.add_button(29, "SOLVE", self.solve)
        self.solve_button.set_enabled(False)      # nu avem încă labirint
        self.add_button(170, "MENU", on_menu)
        self.toolbar.bind("<Configure>", self.center_toolbar)

        self.status = tk.Label(self.frame, text="Press GENERATE", bg=self.colors["bg"],
                               fg=self.colors["text"], font=(font_family(), -22))
        self.status.pack(side="bottom", pady=(0, MARGIN))

        self.canvas = tk.Canvas(self.frame, width=1, height=1, bg=self.colors["bg"],
                                highlightthickness=0)
        self.canvas.pack(expand=True)

    def add_button(self, x, text, command):
        return TextButton(self.toolbar, x, TOOLBAR_HEIGHT / 2, text, 36, self.colors, command)

    def center_toolbar(self, event):
        self.toolbar.move("all", event.width / 2 - self.toolbar_center, 0)
        self.toolbar_center = event.width / 2

    def close(self):
        self.stop_animation()
        self.frame.destroy()

    def fit_cell(self):
        """Cea mai mare celulă cu care labirintul încape în fereastră."""
        self.root.update_idletasks()
        width = self.frame.winfo_width() - 2 * MARGIN
        height = (self.frame.winfo_height() - self.toolbar.winfo_height()
                  - self.status.winfo_height() - 2 * MARGIN)
        return max(4, min(MAX_CELL, width // self.maze.cols, height // self.maze.rows))

    def generate(self):
        self.stop_animation()
        level = next(l for l in LEVELS if l["key"] == self.settings.level)
        self.gen_order = []
        self.maze, _ = generate_level(level, self.gen_order)
        self.path = None
        self.order = None
        self.opened = set()
        self.cell = self.fit_cell()
        self.draw_walls()
        self.solve_button.set_enabled(False)      # până se termină generarea
        self.status.config(text="Generating...")
        done_text = f"{LEVEL_LABELS[level['key']]}  ({self.maze.rows}x{self.maze.cols})"
        self.animate_generation(0, done_text)

    def stop_animation(self):
        """Oprește animația în curs, ca să nu ruleze două în același timp."""
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

    def animate_generation(self, i, done_text):
        """Arată cum sapă DFS-ul: labirintul e deja generat, aici doar refacem pașii lui."""
        if i >= len(self.gen_order):
            self.job = None
            self.draw()                  # labirintul final, cu S și E
            self.solve_button.set_enabled(True)
            self.status.config(text=done_text)
            return
        cell = self.gen_order[i]
        if i > 0:
            prev = self.gen_order[i - 1]
            wall = ((prev[0] + cell[0]) // 2, (prev[1] + cell[1]) // 2)
            # celulă deja săpată = ne întoarcem dintr-o fundătură, deci prev a ieșit de pe stivă
            kind = "free" if cell in self.opened else "stack"
            self.fill_cell(prev, kind)
            self.fill_cell(wall, kind)
        self.opened.add(cell)
        self.fill_cell(cell, "head")
        # de două ori mai rapid decât rezolvarea, pentru că sunt mai mulți pași
        delay = max(1, self.current_delay() // 2)
        self.job = self.root.after(delay, self.animate_generation, i + 1, done_text)

    def solve(self):
        if self.maze is None:
            return
        self.stop_animation()
        self.path, self.order = bfs_with_order(self.maze)
        self.draw()                      # redesenăm labirintul curat
        if self.settings.show_solving:
            self.status.config(text="Searching...")
            self.animate_visited(0)      # pornim animația explorării
        else:
            for cell in self.path or []:
                self.fill_path_cell(cell, "path")
            self.show_result()

    def show_result(self):
        if self.path is None:
            self.status.config(text="No path")
        else:
            self.status.config(text=f"Path found: {len(self.path)} steps")

    def current_delay(self):
        # viteză mare = delay mic
        return 101 - self.settings.speed

    def animate_visited(self, i):
        if i >= len(self.order):         # am terminat de explorat
            self.animate_path(0)         # trecem la desenat drumul
            return
        self.fill_path_cell(self.order[i], "visited")
        self.job = self.root.after(self.current_delay(), self.animate_visited, i + 1)

    def animate_path(self, i):
        self.job = None
        if self.path is None or i >= len(self.path):
            self.show_result()
            return
        self.fill_path_cell(self.path[i], "path")
        self.job = self.root.after(self.current_delay(), self.animate_path, i + 1)

    def fill_path_cell(self, cell, kind):
        """Ca fill_cell, dar lasă S și E cu culorile lor."""
        if cell != self.maze.start and cell != self.maze.exit:
            self.fill_cell(cell, kind)

    def fill_cell(self, cell, kind):
        r, c = cell
        x = c * self.cell
        y = r * self.cell
        self.canvas.create_rectangle(x, y, x + self.cell, y + self.cell,
                                     fill=self.colors["maze"][kind],
                                     outline=self.colors["maze"]["grid"])

    def clear(self):
        self.canvas.delete("all")
        self.canvas.config(width=self.maze.cols * self.cell, height=self.maze.rows * self.cell)

    def draw_walls(self):
        """Labirintul înainte de DFS: totul e perete, doar S e deschis."""
        self.clear()
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                self.fill_cell((r, c), "wall")
        self.fill_cell(self.maze.start, "start")

    def draw(self):
        self.clear()
        maze = self.maze
        for r in range(maze.rows):
            for c in range(maze.cols):
                if (r, c) == maze.start:
                    kind = "start"
                elif (r, c) == maze.exit:
                    kind = "exit"
                elif maze.grid[r][c] == 1:
                    kind = "wall"
                else:
                    kind = "free"
                self.fill_cell((r, c), kind)


class App:
    """Fereastra: ține setările și trece între meniu și joc."""

    def __init__(self, root):
        self.root = root
        self.settings = Settings()
        self.screen = None
        root.title("Maze Solver")
        root.minsize(START_WIDTH, START_HEIGHT)
        self.show_menu()

    def show_menu(self):
        self.open(lambda: MenuScreen(self.root, self.settings, self.show_game, self.exit))

    def show_game(self):
        self.open(lambda: MazeApp(self.root, self.settings, self.show_menu))

    def open(self, make_screen):
        if self.screen is not None:
            self.screen.close()
        self.root.config(bg=self.settings.colors()["bg"])
        self.screen = make_screen()

    def exit(self):
        self.screen.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
