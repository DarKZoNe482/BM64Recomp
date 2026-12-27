# Making extra stages

A guide for whoever (person or agent) adds a battle stage to the game. The stages are character maps in
`make_extra_stages.py`; the script checks them and writes `assets/levels/*.json`, which the game installs as extra
stages at its next start. No C++ change is needed. The macOS app holds a copy of `assets`, made when it is linked: until
then copy the json files into its `Contents/Resources/assets/levels` too.

| File | What it does |
|---|---|
| `make_extra_stages.py` | The stages that ship (`STAGES`), the walking check, writes `assets/levels` |
| `make_cool_stages.py` | The map characters (its docstring), `build()` and the map helpers; the two big stages |
| `preview_stages.py` | Draws the maps as a page: isometric view, plan, section. Needs no game |
| `screenshot.sh` | Opens a level in the real game's editor and takes a picture (macOS) |
| `stage_ideas.py` | Ideas that do not ship, each after one of the game's stages; builds and previews them |
| `make_big_stage.py` | A stage's own arena repeated in four quarters |

## Steps

1. **Idea.** One sentence on what the shape makes players do (see "What makes a good one").
2. **Map.** Add a function to `make_extra_stages.py` that returns the rows. Its docstring is shown by the preview. Add a
   line to `STAGES`: name (letters, digits, spaces; 20 at most), base stage (**0 to 9: Stage Select's number minus 1**),
   function, `rules(minutes, random blocks, bombs, fire)`, outer wall layers, looks (`STAGE1` on stage 1).
3. **Preview.** `python3 tools/levels/preview_stages.py out.html "Name"`. Show it to the person who asked before going
   on: the shape is cheap to change now.
4. **Build.** `python3 tools/levels/make_extra_stages.py`. An assertion names the stage and what is wrong. Pass another
   folder as argument to try something without touching `assets/levels`. Stages not changed must come out the same.
5. **Look at it in the game.** `tools/levels/screenshot.sh assets/levels/name.json out.png` (about 25 s, does not touch
   the player's folder). Do not skip it: wrong textures and holes that cannot be seen show only here.
6. **Document.** The list under "Extra stages" and the feature list in the main `README.md`, and
   `docs/screenshots/extra_<name>.jpg`.

To take a stage away: its function and `STAGES` line, its json, its picture, the README lines. The script does not
delete old json files. Players who have the level already keep their copy, and a changed level does not replace it
either (`active.json`, "installed"): copy it into the owner's `levels` folder, after a look that they did not edit theirs.

## The map

Characters are in the docstring of `make_cool_stages.py`. In short: `.` floor with random blocks, `,` clear floor, `W`
one layer up, `T` two up (`A` with a power bomb block), `X` pillar, `H` hard block, space a hole, `o` soft block, `f b r p s k` items, `1`-`8` starts.
Ramps point where they **rise**: `> < v ^` ground to `W`, `) ( ] [` `W` to `T`. x goes right, z goes down the map,
toward the camera. The outer wall is added by `build()`.

`whole` makes a map from its upper half (half a turn or front/back). Other helpers: `grid_map`, `put`, `rect`, `mirror4` (four-way symmetry), `clear_starts` (starts with free floor around them),
`text`. Order matters, the last one written wins: areas, ramps, blocks, then `clear_starts`, which also wipes blocks
within two tiles of a start. `mirror4` overwrites what was put on one of the four tiles before.

## Rules the scripts check

* A ramp is one tile long, any number wide, and each of its tiles needs the lower level right behind it and the higher one right in front.
* Every start reaches every other and every floor tile on foot. Hard blocks and pillars count as walls, soft ones do not.
* All 8 starts exist, on the ground layer, each with two free ways out.
* At most 40 set blocks (soft and hard); set and random together are cut to 48, the game's limit.

## Making it readable

The owner allows new or changed tiles and shapes when they help one see the level. A look (last value in `STAGES`) maps a
map character, or `"floor"`, to the grid column whose top and sides it is drawn with.

* **Ramps** look like the floor by default: grass on grass cannot be seen. On stage 1 `STAGE1` paves the ramps from the
  ground. Ramps up to `T` keep the grass, which stands out against stone.
* **`T`** looks like `W` by default. `PAVING` (23, 17) tells them apart; it leaves a thin blue line on sides facing left
  and right. Columns next to the stage's own pillars give pillar pictures instead. A source column that the arena itself
  covers with the same character keeps its old look: take another.
* **Holes on stage 1 cannot be seen**: the grass around the arena lies under them too. Use `H` there.
* **What is behind a wall is hidden.** The camera looks from the front (bottom of the map): one row behind a `T` wall
  or a pillar is mostly out of sight. Put prizes in front or on top.

## Things that go wrong

* **Input files.** `build()` reads `tools/eightslots/logs/grid<stage>.out.txt`, which git ignores: on a fresh clone they
  are missing and have to be made with the test mod (`-DDUMP_GRID`, see `tools/eightslots/README.md`). The preview works
  without them.
* **One height per tile.** A map has no floor above a floor, so a bridge is a solid wall for those below. The level format
  stores every layer, so a hollow bridge may be possible; it has not been tried.
* **Outer wall layers** (fifth value in `STAGES`): 1 when no raised floor touches the outer wall, which keeps the wall
  low and the view open. `None` picks a wall above everything one can climb. It needs one layer more than that in the
  base stage; stages 6 to 10 have 3 layers, enough for `T` with a wall of 1.
* **The game** did not quit on a plain `kill`; `screenshot.sh` uses `kill -9` on the process it started.

## Base stages

Tried with *Rampart* (19 x 15, default looks) on each. Number as in Stage Select. With looks chosen and the right size more
of them work (see `STAGES` here and in `stage_ideas.py`):

* 2 and 5: no. Their walkways stay in the air over a changed arena.
* 3: good with its pale stones for `T` and its stairs for ramps.
* 4 and 7: good at 15 x 13; wider, the building's walls hide the sides. Stairs (4) and brick (7) make clear ramps.
* 8: green ramps from the hedge at (20, 8). The side walls' columns have see-through sides: (23, 15) does not.
* 9: a height shows only by the cliff below it: let the cliffs face the camera, pillars beside the ramps.
* 10: at most 17 wide, then the sea covers no floor.

| Stage | At 19 x 15 |
|---|---|
| 1 | Best: clean, nothing in the way |
| 2, 3, 4, 5 | Their own decoration, tall walls or busy floors stay in the picture |
| 6 | Small, far away, between two big posts |
| 7 | Water floor between tall brick walls |
| 8 | Good: wooden ship, but walls and raised floor look alike |
| 9 | Ice: all levels nearly the same colour |
| 10 | Good contrast and holes show the sea, but the sea also covers floor at the left and right edges |

## What makes a good one

The owner found *Twin Towers* and *Rampart* more playable than three earlier stages, now removed: *Fortress* (one keep in
the middle), *Archipelago* (islands and one-tile bridges over the void) and *Duel* (small and flat). They gave no reasons;
these are read from the maps:

* 19 x 15, open ground around the structure, no way to fall off by a wrong step.
* Heights that change the routes: a short exposed way on top against a longer one below, not just a hill to stand on.
* **Ramps two tiles wide.** Asked for by the owner after playing: one tile is hard to walk onto. The arena is an odd
  number of tiles wide, so a ramp cannot sit in its middle: turn the opposite one by half a turn instead of mirroring it.
  A wider ramp also closes the floor beside it (nobody enters from its side): check that no block shuts the rest.
* Several ramps to every level, on different sides, so that nobody can hold one.
* Raised paths two tiles wide where people meet; one tile only where danger is the point.
* Symmetric starts, the best prizes where everyone can contest them.

Not checked so far: whether computer players use the ramps (the main README says the same).
