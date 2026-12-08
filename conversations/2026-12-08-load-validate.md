# Conversație AI — Livrabil 1: load + validate

- **Data:** 2026-12-08
- **Proiect:** Maze Solver (Introducere în Programare, UAIC)
- **Etapă:** Livrabil 1 — definirea formatului de labirint și citirea lui din fișier
- **Unealtă AI:** Claude
- **Rolul AI în această sesiune:** AI a explicat conceptele și a dat indicii; **codul a fost scris manual de student**. AI nu a generat cod funcțional, ci a corectat și ghidat.
- **Commit asociat:** _(completează hash-ul după commit, ex. `git log`)_

---

## 1. Alegerea formatului de labirint

**Student:** Trebuie să fac proiectul maze solver la IP, în Python. Etapele: format labirint, algoritm de pathfinding, generator cu niveluri de dificultate, încărcare din PNG.

**Claude (rezumat):** A recomandat o **grilă de ocupare (occupancy grid)** salvată ca text:
- `#` = perete, `.` = drum liber, `S` = start, `E` = exit.

Motivație: pathfinding trivial (BFS/DFS peste celulele libere), mapare directă din PNG (pixel negru → `#`), diff curat în git, debugging ușor (vezi labirintul direct în fișier). Compromisul (mai mult spațiu decât reprezentarea pe biți de perete) e irelevant pentru proiect.

Student a ales: să lucreze pas cu pas, scriind el codul și cerând indicii unde se blochează. Pentru livrabil 1 — doar citirea (load) testată pe 2-3 exemple.

---

## 2. Clasa Maze — load

**Student a scris:**

```python
class Maze:
    def __init__(self):
        self.rows = 0
        self.cols = 0
        self.grid = []
        self.start = None
        self.exit = None

    def load(self, path):
        with open(path, "r") as f:
            lines = f.readlines()
        first = lines[0].split()
        self.rows = int(first[0])
        self.cols = int(first[1])

        for i in range(1, self.rows + 1):
            line = lines[i].rstrip("\n")
            self.grid.append(list(line))
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == "S":
                    self.start = (r, c)
                elif self.grid[r][c] == "E":
                    self.exit = (r, c)
```

**Claude — observații (indicii, nu soluții):**
- Alegere validă a formatului cu antet `rows cols`; compromis: dimensiunile devin redundante și pot intra în contradicție cu conținutul. Avantaj gratis: bucla `range(1, rows+1)` ignoră liniile goale de la final.
- **Întrebare:** ce se întâmplă dacă apelezi `load` de două ori pe același obiect? (`self.grid` doar face `append` → ar trebui resetat la începutul lui `load`, împreună cu `start`/`exit`).
- Încredere oarbă în `self.cols` în bucla interioară → `IndexError` dacă o linie e mai scurtă.
- Robustețe de adăugat: ce faci dacă lipsește `S` sau `E`?

---

## 3. Metoda validate

**Claude a explicat:** o metodă `validate` care numără `S` și `E`; semnalarea problemei prin `raise ValueError("mesaj clar")` (idiomatic pentru „date invalide"); verificarea cu `is None`, nu `== None`; apelarea lui `validate` la finalul lui `load` ca un fișier stricat să crape imediat.

**Student a scris bucla de numărat:**

```python
s_count = 0
e_count = 0
for row in self.grid:
    for c in row:
        if c == "S":
            s_count += 1
        if c == "E":
            e_count += 1
```

**Claude:** corect și Pythonic (iterare directă peste rânduri/caractere). A mai rămas: pus într-un `def validate(self):`, verificările după buclă, `raise` când `count != 1` (nu `== 0`, ca să prinzi și cazul cu două starturi).

**Iterații pe indentare (greșeli prinse și corectate de student):**
1. Prima dată `if`-urile și `return` erau *în interiorul* buclei `for row` → verificau după primul rând și crăpau pe un labirint valid.
2. Apoi au fost duse *prea* la stânga (sub nivelul metodei) → ieșeau complet din `validate`.
3. Corect: la același nivel de indentare cu `s_count = 0`, în afara buclei.

**Student a mai adăugat din proprie inițiativă** o verificare de dreptunghiularitate (`if len(row) != self.cols: raise ValueError(...)`) — rezolvă fragilitatea semnalată la pasul 2.

**Formă finală a verificărilor:**

```python
if s_count != 1:
    raise ValueError("Trebuie exact un S")
if e_count != 1:
    raise ValueError("Trebuie exact un E")
return True
```

(cu indentare consecventă la 4 spații, PEP 8)

---

## 4. Întărire load + metode ajutătoare

Student a extins codul din proprie inițiativă:

- **Reset la începutul lui `load`** (`self.grid = []`, `self.start = None`, `self.exit = None`) — rezolvă bug-ul de idempotență semnalat la pasul 2 (apel repetat pe același obiect).
- **Validare robustă a intrării:** fișier gol, prima linie cu exact 2 numere, `try/except ValueError` la conversia în `int`, verificare că fișierul are suficiente rânduri.
- **`in_bounds(r, c)`** și **`is_wall(r, c)`** — metode ajutătoare necesare la pathfinding.
- **`__str__`** în loc de o metodă `afiseaza()` separată — `"".join(row)` pe fiecare rând + `"\n".join(...)`, astfel `print(maze)` afișează direct labirintul (idiomatic Python).

```python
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
```

**Observații AI (indicii):** de confirmat că `load` încă apelează `self.validate()` la final (verificările exact-un-S/E și dreptunghiularitate stau în `validate`). `is_wall` nu verifică limitele — ok cât timp se apelează `in_bounds` înainte.

---

## 5. Următorii pași stabiliți
- **Afișare:** rezolvată prin `__str__` (`print(maze)`).
- **Fișiere de test:** 2-3 `.txt` (unul mic valid, unul intenționat stricat fără `E` pentru a testa `validate`).
- Rulare și verificare că ce se afișează e identic cu fișierul.

---

## 6. Note de versionare (git)
- Commit-uri marcate `[manual]` / `[AI]` conform criteriului de notare.
- Conversațiile AI salvate în folderul `conversations/`, legate de commit-uri în ambele sensuri (fișierul referă hash-ul, mesajul de commit referă fișierul).
