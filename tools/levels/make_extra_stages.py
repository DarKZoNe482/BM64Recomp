"""Builds the extra stages that come with the game (assets/levels), from character maps as in make_cool_stages.py.
Input and usage as there; the default out folder is assets/levels.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_cool_stages import (DIRS, HERE, RAMP0, RAMP1, build, clear_starts, crossroads, grid_map, labyrinth, mirror4,
                              put, rect, rules, text, top)


def check_connected(name, rows):
    """Every start reaches every other on foot: level steps, and ramps along their direction. Soft blocks can be broken."""
    w, d = len(rows[0]), len(rows)
    ramp = lambda ch: DIRS[RAMP0.get(ch) or RAMP1[ch]] if ch in RAMP0 or ch in RAMP1 else None

    def height(x, z, dx, dz):
        """Height of a tile's edge toward (dx, dz), None if one cannot stand or cross there."""
        ch = rows[z][x]
        if top(ch) is None or ch == "H":
            return None
        r = ramp(ch)
        if r is None:
            return top(ch)
        return top(ch) + 1 if r == (dx, dz) else top(ch) if r == (-dx, -dz) else None

    starts = [(x, z) for z in range(d) for x in range(w) if rows[z][x] in "12345678"]
    seen, queue = {starts[0]}, [starts[0]]
    while queue:
        x, z = queue.pop()
        for dx, dz in DIRS.values():
            to = (x + dx, z + dz)
            if 0 <= to[0] < w and 0 <= to[1] < d and to not in seen:
                a, b = height(x, z, dx, dz), height(*to, -dx, -dz)
                if a is not None and a == b:
                    seen.add(to)
                    queue.append(to)
    assert all(s in seen for s in starts), f"{name}: a start is cut off"
    lost = [(x, z) for z in range(d) for x in range(w) if top(rows[z][x]) is not None and rows[z][x] != "H" and (x, z) not in seen]
    assert not lost, f"{name}: nobody reaches {lost}"


def twin_towers():
    """Three levels: two towers on terraces, joined at the top by a bridge that is a wall for those on the ground."""
    w, d = 19, 15
    m = grid_map(w, d)
    rect(m, 1, 3, 17, 11, ",")                 # a clear way around the towers
    for x0, x1, t0, t1 in ((2, 6, 4, 6), (12, 16, 12, 14)):
        rect(m, x0, 4, x1, 10, "W")
        rect(m, t0, 6, t1, 8, "T")
    rect(m, 7, 7, 11, 7, "T")                  # the bridge
    for x in (4, 13):                          # terrace to top; all ramps are two tiles wide
        rect(m, x, 5, x + 1, 5, "]"); rect(m, x, 9, x + 1, 9, "[")
    for z in (4, 9):                           # ground to terrace, from the middle
        rect(m, 7, z, 7, z + 1, "<"); rect(m, 11, z, 11, z + 1, ">")
    rect(m, 1, 7, 1, 8, ">"); rect(m, 17, 6, 17, 7, "<")       # and from outside
    put(m, 9, 6, "H"); put(m, 9, 8, "H")       # a rock on each side of the bridge
    for x, z, ch in ((2, 4, "O"), (3, 1, "X"), (6, 1, "X"), (5, 2, "o"), (4, 0, "f")):
        mirror4(m, x, z, ch)
    put(m, 2, 4, "P"); put(m, 16, 10, "P")
    put(m, 9, 3, "r"); put(m, 9, 11, "k")
    clear_starts(m, {(0, 0): "1", (w - 1, d - 1): "2", (w - 1, 0): "3", (0, d - 1): "4",
                     (9, 0): "5", (9, d - 1): "6", (0, 6): "7", (w - 1, 8): "8"})
    return text(m)


def rampart():
    """Two levels: a raised ring around a court on the ground; the way to the prizes is up, along the ring and down."""
    w, d = 19, 15
    m = grid_map(w, d)
    rect(m, 2, 2, 16, 12, ",")                 # a clear way around the ring
    rect(m, 3, 3, 15, 11, "W")
    rect(m, 5, 5, 13, 9, ",")                  # the court
    rect(m, 9, 2, 10, 2, "v"); rect(m, 8, 12, 9, 12, "^")      # up from outside; all ramps are two tiles wide
    rect(m, 2, 7, 2, 8, ">"); rect(m, 16, 6, 16, 7, "<")
    rect(m, 5, 5, 5, 6, "<"); rect(m, 13, 8, 13, 9, ">")       # up from the court
    rect(m, 12, 5, 13, 5, "^"); rect(m, 5, 9, 6, 9, "v")
    rect(m, 8, 7, 10, 7, "H")                  # rocks, not a hole: on stage 1 grass shows in it
    for x, z, ch in ((3, 3, "O"), (6, 3, "Q"), (4, 7, "Q"), (7, 6, "X"), (4, 1, "X"), (1, 4, "X"), (6, 0, "f"),
                     (0, 4, "b"), (2, 2, "o")):
        mirror4(m, x, z, ch)
    put(m, 9, 6, "p"); put(m, 9, 8, "r"); put(m, 5, 7, "k"); put(m, 13, 7, "k")
    clear_starts(m, {(0, 0): "1", (w - 1, d - 1): "2", (w - 1, 0): "3", (0, d - 1): "4",
                     (9, 0): "5", (9, d - 1): "6", (0, 7): "7", (w - 1, 7): "8"})
    return text(m)


TURN = str.maketrans("><v^)(][12345678", "<>^v()[]21436587")     # half a turn
FLIP = str.maketrans("v^][12345678", "^v[]43216587")             # front/back


def whole(rows, turn=True):
    """The map from its upper half and middle row; the lower half is the upper one turned by half a turn, or flipped (None:
    rows is the whole map). The floor around the starts is cleared."""
    if turn is not None:
        rows = rows + [(r[::-1].translate(TURN) if turn else r.translate(FLIP)) for r in rows[-2::-1]]
    m = [list(r) for r in rows]
    clear_starts(m, {(x, z): ch for z, r in enumerate(rows) for x, ch in enumerate(r) if ch in "12345678"})
    return text(m)


def stone_garden():
    """After stage 1 (the paved diamond): the diamond is raised and cut in four by two lanes that cross at the prize."""
    return whole(["1,.f..,,,5,,,..f.,3",
                  ",X.o...,,,,,...o.X,",
                  "....,,WW,,,WW,,....",
                  "b..,,WWW<,>WWW,,..b",
                  "..,,OWQW<,>WQWO,,..",
                  "7.,WWWWW,,,WWWWW,.,",
                  ",,,,^^,,X,X,,^^,,,,",
                  ",,r,,,,,,p,,,,,,r,,"])


def locks():
    """After stage 2 (the canal): two long banks joined by two dikes; the canal between them is cut into three basins."""
    return whole(["1,.f..,,5,,..f.,3",
                  ".,....X,,,X....,.",
                  "..,vv,..b..,vv,..",
                  ",.WWWWQWWWQWWWW.,",
                  "o.WOWWWWXWWWWOW.o",
                  ",.WWWQWWWWWQWWW.,",
                  "7,.>WW^^,,,WW,.,,",
                  ",,,>WW,,p,,WW<,,,"])


def four_corners():
    """After stage 4 (the sunken basin): everyone starts down in a cross of trenches, below four terraces."""
    return whole(["WWWW5.,.,.7WWWW",
                  "WOWQ,..b..,QWOW",
                  "WWWW<,...,>WWWW",
                  "QWWW<,...,>WWWQ",
                  "1^^.,X...X,.^^3",
                  ",,,.f,H,H,f.,,,",
                  ".k...,,p,,...k."])


def catwalks():
    """After stage 5 (the castle hall): walkways cross above the floor and meet at a lookout, the highest point."""
    return whole(["1,..f..,,5,,..f..,3",
                  ",..,vv..,,,..vv,..,",
                  "..X,WW.o...o.WW,X..",
                  ".b.,WW<,...,>WW,.b.",
                  "...,WW<,.r.,>WW,...",
                  "o..,OW,,,,,,,WO,..o",
                  ",>WWWWW)TTTWWWWWW,,",
                  "7>WWWWW)TAT(WWWWW<8"])


def halfpipe():
    """After stage 6 (the slide): slopes on both sides rise two levels from a valley where everyone starts."""
    return whole(["TTTWW1,..5..,3WWTTT",
                  "TTTWO,..X,X..,OWTTT",
                  "TT(W<,.......,>W)TT",
                  "TT(W<,.b...b.,>W)TT",
                  "TTTWQ..X...X..QWTTT",
                  "TATWW.,,,o,,,.WWTAT",
                  "TT(W<,,..H..,,>W)TT",
                  "TT(W<7,.fpf.,8>W)TT"])


def looks(floor=None, raised=None, high=None, ramps=None, wall=None):
    """Sources for build(): the stage's columns that floors, raised floors, the top level, ramps and walls
    (outer wall and pillars) look like."""
    d = {"floor": floor, "T": high or raised, "#": wall, "X": wall}
    d.update({ch: raised for ch in "WQOP"})
    d.update({ch: ramps for ch in "><v^)(]["})
    return {k: v for k, v in d.items() if v}


# Stage 1's looks: pale paving for ramps from the ground, which are hard to see as grass on grass, and for the top level.
PAVING = (23, 17)
STAGE1 = {"floor": (18, 11), "T": PAVING, **{ch: PAVING for ch in RAMP0}}

# name, base stage (0 to 9), map, rules, outer wall layers (None: automatic), looks (see README.md)
STAGES = [
    ("Twin Towers", 0, twin_towers, rules(3, 24), 1, STAGE1),
    ("Rampart", 0, rampart, rules(3, 24), 1, STAGE1),
    ("Stone Garden", 0, stone_garden, rules(3, 24), 1, STAGE1),
    ("Locks", 9, locks, rules(3, 24), 1, looks(ramps=(16, 9))),
    ("Four Corners", 3, four_corners, rules(3, 20), None, looks((18, 15), (17, 9), None, (23, 10))),
    ("Catwalks", 7, catwalks, rules(3, 24), 1, looks(ramps=(20, 8), wall=(23, 15))),
    ("Halfpipe", 0, halfpipe, rules(3, 24), None, STAGE1),
    ("Big Crossroads", 0, crossroads, rules(4, 40), None, None),
    ("Big Labyrinth", 7, labyrinth, rules(5, 30), None, None),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "assets", "levels")
    for name, stage, make, stage_rules, tall, sources in STAGES:
        rows = make()
        check_connected(name, rows)
        build(name, stage, rows, stage_rules, out, tall, sources)
