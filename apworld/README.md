# Crossword apworld (grid-aware fork)

This is the **Crossword** world for Archipelago, created by **jm771 (JHeard)**.
Upstream: https://github.com/jm771/apworld_crossword (`worlds/crossword`), under the MIT license in [crossword/LICENSE](crossword/LICENSE).

## What this fork changes

A few backward-compatible additions. Items, locations and logic are unchanged, and YAMLs written for the original still work.

**1. Grid layout in slot data.** Slot data gets an extra `grid` key, so web clients can draw the real puzzle.
- `puz_parser.parse_grid_layout()` reads the grid's width, height, black squares, circled squares, title and author from the `.puz`. It does **not** include solution letters.
- It also adds `shaded`: indices of gray shaded squares, from a `SHAD` section our NYT downloads add (1 byte per square); those squares are also circled in `GEXT` so other apps still mark them, and `circles` leaves them out.
- It also adds `rebus`: `{square index: full answer}` for squares holding several letters (from the `.puz` GRBS/RTBL sections). Clue answers keep only the first letter, as before, so items, Cross Letters and older clients are unchanged; the web client accepts either the full rebus or its first letter.
- `CrosswordWorld.fill_slot_data()` adds the result as `slot_data["grid"]`. Clients that don't know about it ignore it.

**2. Random library puzzles.** `puz_file_path` and `puz_file_contents` are now optional. With neither set, `generate_early` picks a random unplayed `.puz` from the host's library (`library.py`).
- New options: `puzzle_source` (`any`, `usa`, `beq`, `tny`, `tnym`, `grdq`, `nyt`, `nytm` or any library subfolder name; default `nyt`; `any` never picks the private `nyt`/`nytm` folders) and `puzzle_size` (`mini`, `daily`, `big`, `any`; default `daily`), and `gimmick` (only puzzles with symbol or blank squares; there are few of these).
- The library folder is a host setting, `crossword_options.library_path` in `host.yaml` (default `crossword_library`).
- Picked puzzles are added to `played.json` in the library once generation succeeds, and two Crossword slots in one seed never get the same puzzle.
- The spoiler log names the puzzle.

**3. DeathLink, TrapLink and traps.** New options: `death_link` (the standard AP option), `death_link_lives` (default 20), `trap_link` and `trap_percent` (default 10).
- `trap_percent` turns that share of the Cross Letter items into twelve new trap items, ids 3-14 (classification `trap`).
  - Ids 3-7 are Spanish, Blackout, Scramble, Fog and Reverse Trap. Ids 8-14 are German, French, Latin, Greek, Gaelic, Portuguese and Italian Trap.
  - `trap_weights` (a dict of trap name to weight) sets the mix. Traps get slots in proportion to their weights, and leftover slots go to the largest remainders, with ties broken at random.
    - A trap that's left out or set to 0 is removed. If every weight is 0, there are no traps.
    - The default (languages 1, the others 2) makes half the traps language traps.
  - Slot data gets `traps_allowed` (traps with weight above 0). The client ignores TrapLink traps not on that list.
  - New traps must be appended to `TRAP_NAMES`, because the web client knows the ids.
  - `cross_letters_per_reward` divides by the Cross Letters that remain, so collecting all of them still fills the grid.
  - The item group `Traps` covers all twelve.
- Slot data gets `death_link`, `death_link_lives` and `trap_link`. The web client does the rest: it joins the DeathLink/TrapLink tags, counts lives, wipes words, and runs the trap queue.
- With `trap_percent: 0` and both links off, the item pool is the same as before.

**4. Cross Letter taper.** New option `cross_letter_taper` (default on).
- Each square goes into `cross_letters` once (crossed squares used to be listed once per word).
- Slot data gets `cross_letter_schedule`: how many letters are revealed in all after each Cross Letter item. It's a straight-line ramp from big down to 1 per item that adds up to the `cross_letter_alloc_percent` total.
  - With 1 letter per item or fewer, it's flat.
  - The web client gives items past the end of the list 1 letter each. Clients that don't know the key use `cross_letters_per_reward`, which is still sent.
- The web client picks the squares itself, in either mode: the first square in `cross_letters` order that doesn't finish a word, preferring empty squares but taking a typed or solved one before finishing a word. A finished word sends a check that can bring another Cross Letter, so this stops the chain that used to solve the end of a solo seed. Symbol squares come last. Picks are saved in the slot's data storage, so they never move.

## Build

`dist/crossword.apworld` is this folder zipped with `crossword/` at the root. Install it by copying it into Archipelago's `custom_worlds` folder. Only the person generating the game needs it.
