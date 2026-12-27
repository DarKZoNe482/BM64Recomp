"""Ideas for extra stages, each after one of the game's battle stages. They do not ship: to take one in, move its
function and its STAGES line to make_extra_stages.py (see README.md).
Usage: stage_ideas.py <out folder> [name ...]        writes the level json files (input as in make_cool_stages.py)
       stage_ideas.py --preview <out.html> [name ...]    draws them, see preview_stages.py
"""
import sys

import make_extra_stages
from make_extra_stages import build, check_connected, looks, rules, whole

def ziggurat():
    """After stage 3 (the pyramid): three levels with stairs on all four sides, never above each other: each level is
    walked around before the next."""
    return whole(["1,,.bf.,,5,,.fb.,,3",
                  ",,X.X...,,,...X.X,,",
                  ",..,,,,,,,,,vv,,,..",
                  ",..OWWWWWWWWWWWWO..",
                  "..,WWWQWWWWWWQWWW..",
                  "..>WWWW]]WWQWWWWW,.",
                  "7,>WWW)TTTTTWQWWW,.",
                  ",,,WWW)TTATT(WWW,,,"])


def five_keeps():
    """After stage 7 (five brick posts): the posts become five small keeps, each with a way up; two of them touch the middle one."""
    return whole(["1,..f,,5,,f..,3",
                  ",.,,,..,..,,,.,",
                  ".,WWW<.r.>WWW,.",
                  "b,WOW<,,,>WOW,b",
                  ".,^^WWvv,,^^,,.",
                  "7.,,>WWWWW,,,.,",
                  ",o,,>WWPWW<,,o,"])


def galleon():
    """After stage 8 (the ship): a pointed bow, a raised deck fore and aft, masts and cargo between them."""
    return whole(["XXX1,.f.,5,.f.,3WWW",
                  "XX,,..o.,,,.o.,,WWW",
                  "X,,........,..,>WWW",
                  "7,WWW,.X..,..X,>WOW",
                  ",,WQW<,..,,,.,,,WWW",
                  ",,WWW<,,.,,,,,,,WQW",
                  ",>WWW,,.H,,,H,,>WWW",
                  ".>WPW,X,.r.,X,,>WPW"], turn=False)


def glacier():
    """After stage 9 (the ice field): ice shows a height only by the cliff below it, so all cliffs face the camera: a field,
    a terrace behind it and the summit."""
    return whole(["WWWWWWWWWWWWWWWWWWW",
                  "WOWWXWWWWWWWWWXWWOW",
                  "WWWW)TTTTATTTT(WWWW",
                  "WQWW)TTTTTTTTT(WWQW",
                  "WWQWXX[[XWX[[XXWQWW",
                  "WWWWWWWWWPWWWWWWWWW",
                  "WX^^XWWX^^^XWWX^^XW",
                  "7,,,,,.,,,,,.,,,,,8",
                  ",...X..o.,.o..X...,",
                  "..b......r......b..",
                  "1,.X..H.....H..X.,3",
                  ".,..o...,,,...o..,.",
                  "..X...f.....f...X..",
                  ".,..o....,....o..,.",
                  "4,..,.5.,.,.6.,..,2"], None)


def pinwheel():
    """After stage 10 (four posts around the middle): four raised arms turn around an open court; a ramp at both ends of
    each."""
    return whole(["1,.f.,,,5,,,.f.,3",
                  ",....X.,,,.X....,",
                  "..>WWWWWWW<,vv..b",
                  "..>WOWWWQW<,WW...",
                  "o.,,,,,,,,,,WW,.o",
                  "..,vv,X,.,X,WQ,..",
                  "7,,WW,,oHo,,WW,,,",
                  ",,,WW,k,p,k,WW,,,"])


# As in make_extra_stages.py.
STAGES = [
    ("Ziggurat", 2, ziggurat, rules(3, 24), 1, looks((23, 20), (17, 16), (19, 13), (23, 15))),
    ("Five Keeps", 6, five_keeps, rules(3, 20), None, looks(ramps=(20, 12))),
    ("Galleon", 7, galleon, rules(3, 24), None, looks(None, (23, 15), None, (20, 8), (23, 15))),
    ("Glacier", 8, glacier, rules(3, 24), 2, None),
    ("Pinwheel", 9, pinwheel, rules(3, 24), 1, looks(ramps=(16, 9))),
]

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--preview":
        make_extra_stages.STAGES[:] = STAGES
        import preview_stages
        preview_stages.main(sys.argv[2], sys.argv[3:])
    else:
        for name, stage, make, stage_rules, tall, sources in STAGES:
            if len(sys.argv) == 2 or name in sys.argv[2:]:
                rows = make()
                check_connected(name, rows)
                build(name, stage, rows, stage_rules, sys.argv[1], tall, sources)
