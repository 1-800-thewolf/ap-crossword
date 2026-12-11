# AP Crossword

Play the **Crossword** world in an Archipelago multiworld from your phone's browser. No app, no install.

**▶ Play: https://1-800-thewolf.github.io/ap-crossword/**

## How the Crossword world works

The Crossword world turns a real crossword puzzle into an Archipelago game:

- **Locations = clues.** Every clue you solve is a check, and it can send an item to anyone in the multiworld.
- **Items = help for your puzzle.** Two kinds are shuffled into the multiworld, so other players find most of them in their games:
  - **Clue Unlock:** reveals more clues. You start with about 10% of the clues visible.
  - **Cross Letter:** fills in letters on the grid (shown in blue). The first ones fill several squares each, and they shrink to 1 square each by the end. They avoid squares that would finish a word while any other square is left (even a square you've already solved), so they help without setting off a chain that solves the rest of the puzzle for you.
- **Goal:** solve every clue.

You'll usually run out of open clues and wait on your friends' progress, the same way a locked area in any other Archipelago game waits on items.

## Connecting from your phone

You need three things from your host: the **room address** (e.g. `archipelago.gg:38281`), your **slot name**, and the **room password**, if there is one.

1. Open **https://1-800-thewolf.github.io/ap-crossword/** in Safari (iPhone) or Chrome (Android).
2. Enter the **port** from the room page; the address is already filled in as `archipelago.gg`. Then add your slot name and password. Next time, the page remembers the address, port and slot you last used, so you'll usually only need to change the port for a new room. If you play on someone's own server, type its address once and it's remembered too.
3. Tap **Connect**. The grid appears, and the dot at the top left turns green when you're connected.

**Faster:** your host can send a link that fills everything in and connects right away:

```
https://1-800-thewolf.github.io/ap-crossword/?hostport=archipelago.gg:38281&name=YourSlot
```

**Make it feel like an app:** in Safari, **Share → Add to Home Screen**; in Chrome, **⋮ → Add to Home screen**. The page also remembers the last server and slot you used.

### Playing

- **Tap a square** to select it. **Tap it again**, or tap the clue bar, to switch between Across and Down. Use **‹ ›** to jump between open clues.
- Type with the **on-screen keyboard** at the bottom. It's built in, so your phone's keyboard won't cover the grid.
- A clue is **checked automatically** once every letter is right. It turns green and locks.
- **Hatched squares** belong only to clues that are still locked, but you can type anywhere. If you work out a locked clue from its crossings (or guess it), it counts: the check is sent right away and the clue text appears. This is solving out of logic, the same as sequence-breaking in other Archipelago games.
- **Notifications** pop up when items arrive, when new clues unlock, and when a clue you solve sends an item to someone ("Sent Hookshot → Alice"). If they get in the way, tick **Hide pop-up notifications** at the top of the Feed tab. Items sent and received still appear in the feed.
- **Solved words turn green** from end to end.

### DeathLink and traps

These are on only if your host turned them on in your YAML.

- **DeathLink lives:** the ❤ counter at the top. A word that's completely filled in and wrong flashes red and costs a life. That includes locked clues guessed from crossings.
  - Typing the same wrong spelling again is free.
  - One letter costs at most one life, even when it completes two wrong words at once.
  - Changing a letter in a full word costs a life each time it makes a new wrong spelling. Retyping a whole word from its first square counts once, when you reach the end.
- **Out of lives:** you send a DeathLink to everyone with DeathLink on, and your lives refill.
- **When someone else dies:** one of your solved words is wiped (marked 💀).
  - Type it in again to repair it. Its check stays sent and your blue Cross Letters stay put.
  - Shared squares are emptied too, so solved crossings show a gap until you repair it.
  - Wiped words don't stop you finishing the puzzle.
- **Traps** each last one minute. The icons and seconds left show at the top.
  - **Language traps** (Spanish, German, French, Latin, Greek, Irish Gaelic, Portuguese, Italian): clues in that language. If the translator can't be reached, clues go backwards instead.
    - Only one language shows at a time. Another language trap waits in the queue and springs when the current one wears off.
    - By default, 8 in 15 of your traps are language traps. The host can change the mix, or remove traps, with `trap_weights` in your YAML.
  - **Blackout:** a third of all the clue letters across the puzzle turn to █, picked at random, so some clues lose most of theirs and others hardly any.
  - **Scramble:** keyboard keys swap places. On a computer the on-screen keyboard appears and physical letter keys stop typing, so you have to click the keys. Arrows and Backspace still work.
  - **Fog:** your typed letters blur.
  - **Reverse:** clues written backwards.
- **Trap timing:**
  - A trap that arrives while you're playing springs at once.
  - If others are already waiting (🪤×N), it joins the end of the line.
  - Traps that came in while you were away spring one at a time, 10 to 60 seconds apart.
  - Timers pause while the page is in the background.
- **TrapLink:** your own traps are also passed to other TrapLink games. Their Ice, Freeze, Fog, Darkness, Confusion, Blind and Reverse traps reach you as the matching crossword trap. Literature and Exposition traps become a random language trap. Other trap names are ignored.
- **Saving:** lives, wiped words and waiting traps are saved on the server, so reloading or switching phones doesn't reset them.

### Feed and Hints

Below the grid are three tabs: **Clues**, **Feed** and **Hints**.

- **Feed:** the multiworld's message log, with real item and location names. **Mine** shows what you sent and received plus hints about you, **Everyone** shows the whole room, and **Chat** shows only chat. The box at the top sends chat and server commands. For example, `!hint Clue Unlock` asks where your next unlock is (it costs hint points like any `!hint`).
- **Hints:** two lists.
  - **In your crossword:** clues that hold a hinted item, e.g. "37 Down → Alice's Hookshot · priority". Unlocked clues are listed first; tap one to jump to it.
  - **Your items elsewhere:** where your Clue Unlocks and Cross Letters are in other players' games.
- On the grid, a **corner flag** marks the first square of every hinted clue (pink for priority hints), and the clue bar shows what the clue holds.
- **Rebus squares** (several letters in one square): tap **Rebus** (or press Esc on a keyboard), type all the letters, then tap it again. Typing just the first letter also counts. Once solved, the square shows the full rebus.
- **Gimmick squares** (some NYT puzzles put a symbol like `-`, `/` or `:` in a square, or leave one blank): tap **Sym** for a row of symbols and type it like a letter. A blank square counts as right when it's left empty: tap **Blank**, press Space, or just skip it. Cross Letters only reveal symbol squares after every letter square.
- **Accented letters** (like `Ñ` or `É`): type the plain letter (`N`, `E`).
- **Clue formatting:** italics, bold, underline, strikethrough, superscript and subscript show as in the paper (some Thursday tricks depend on them), and NYT's gray shaded squares are shaded rather than circled.
- On a computer, a physical keyboard works too: letters, symbols, Backspace, arrow keys (an arrow across/down also switches direction), Tab for the next clue, Space to leave a square empty and move on.

### Signal drops and closed tabs

Your letters are saved on your phone. If the phone sleeps, you switch apps or you lose signal, the page reconnects on its own when you come back; the dot turns yellow while it retries. Anything you solved while offline is sent once you're back. Letters are saved per phone and browser, so switching devices mid-game keeps your solved clues (the server tracks those) but not half-filled answers.

### Can't connect?

- **"Couldn't connect":** check the room address and port. Rooms on archipelago.gg get a new port when they restart after being idle, so check the room page for the current one.
- **"InvalidSlot":** the slot name has to match exactly, including capital letters.
- **Host runs the server on their own PC:** this site can't connect to that. Browsers only allow a secure (`https`) page to make secure connections, and a home server usually doesn't offer them. Ask the host to use archipelago.gg, or see [Hosting on your own PC](#hosting-on-your-own-pc).
- **The puzzle shows rows of boxes instead of a grid:** the game was generated with the original Crossword apworld. It's fully playable, just without the grid view. Hosts: use the apworld from this repo to get the grid.

---

## For the host

Set up everything else the usual way. The crossword only adds a YAML.

1. **Install the apworld once:** copy [`dist/crossword.apworld`](dist/crossword.apworld) into your Archipelago `custom_worlds` folder. Only the person generating needs it; players never do.
2. **Add a crossword YAML** to the `Players` folder. The short version lets the apworld pick a random unplayed puzzle from your library when you generate:

   ```yaml
   name: Philip
   game: Crossword
   Crossword:
     puzzle_source: nyt      # nyt (default, your NYT downloads), any, usa (easier), grdq (British), tny (medium-hard), beq (harder), tnym (minis), nytm (NYT minis), or a subfolder
     puzzle_size: daily      # mini, daily (15x15), big (Sunday-size), or any; not needed for tnym/nytm
     gimmick: false          # true forces a puzzle with symbol or blank squares; there are only ~20 (all NYT), so pair it with puzzle_source: nyt
     death_link: false       # wrong answers cost lives; run out and you send a DeathLink
     death_link_lives: 20    # wrong answers allowed per DeathLink
     trap_link: false        # share traps with other TrapLink games
     cross_letter_taper: true # Cross Letters start big and shrink to 1 square each; false = the same amount every time
     trap_percent: 10        # percent of Cross Letter items that become traps (0 for none)
     trap_weights:           # how often each trap shows up; 0 (or leaving it out) removes it
       Spanish Trap: 1
       German Trap: 1
       French Trap: 1
       Latin Trap: 1
       Greek Trap: 1
       Gaelic Trap: 1
       Portuguese Trap: 1
       Italian Trap: 1
       Blackout Trap: 1
       Scramble Trap: 2
       Fog Trap: 2
       Reverse Trap: 2
   ```

   For only Spanish traps, write `trap_weights: {Spanish Trap: 1}`. To drop French and Italian, set those two to 0. A trap set to 0 is also ignored when another game sends it over TrapLink.

   The same file works game after game, since each generation picks a fresh puzzle and records it in `library/played.json`. The spoiler log names the puzzle that was picked. To choose an exact puzzle instead, set `puz_file_path` to a `.puz` file, or run `tools/get_crossword.bat`, which bakes a puzzle into the YAML.
3. **Generate** as usual, alongside everyone else's YAMLs.
4. **Upload** the `AP_*.zip` at https://archipelago.gg/uploads and create a room.
5. **Send the crossword player** the play link with `?hostport=archipelago.gg:PORT&name=SLOT` filled in.

Put a password on the room if you don't want strangers wandering in.

### Puzzle library

The apworld finds the library through `host.yaml` in your Archipelago folder:

```yaml
crossword_options:
  library_path: "C:/path/to/ap-crossword/library"
```

Without that entry, it looks in `crossword_library` inside the Archipelago folder.

`tools/get_crossword.bat` bulk-downloads puzzles into `library/` (menu option **2**, or `get_crossword.bat stock --count all`). It skips puzzles you already have and filters out grids the world can't handle. Ctrl+C is safe; the next run picks up where it stopped.

| Source | Puzzles | Feel |
|---|---|---|
| `usa`: USA Today daily | ~5,900 (2010 on) | Easier, like NYT Mon–Wed |
| `beq`: Brendan Emmett Quigley | ~1,930 (2008 on) | Harder, like NYT Thu–Sat |
| `tny`: The New Yorker | ~1,370 (2018 on) | Medium to hard, NYT Wed–Fri feel; Mondays are the hardest |
| `grdq`: Guardian Quick | ~8,500 (numbered, back to about 2000) | Straight (non-cryptic) clues, easy to medium; 13×13 British-style grid where about half the squares belong to only one clue |
| `tnym`: New Yorker Mini | ~200 (2024 on, about two a week) | 5×5 minis; picks a mini without needing `puzzle_size` |

Only sources whose `robots.txt` allows automated downloads are used. Puzzles stay on your PC and aren't committed to this repo. The tool can also grab today's free NYT Mini (`nytm`), today's puzzle from other outlets (e.g. `uni`), or NYT puzzles if you have a subscription. It needs Python 3.10–3.13 and uses `uv` if it's installed.

**Your own NYT puzzles:** NYT downloads (menu option 6) are saved to `library/nyt` and `library/nytm`, which git ignores. To save some without playing yet, use `get_crossword.py nyt --date 2024-05-01..2024-05-07 --keep` (up to a week at a time, spaced out). Then play one with `puzzle_source: nyt` or `get_crossword.py random --from nyt`. These folders are never bulk-stocked and `any` never picks them, so NYT puzzles don't end up in shared games by accident. Host those games on your own PC rather than archipelago.gg so the puzzle stays on this computer. Puzzles saved before 2026-12-10 lost their clue italics and show shaded squares as circles; `--refresh` in place of `--keep` downloads the same dates again with both.

### Hosting on your own PC

The public site can't reach a home server (see [Can't connect?](#cant-connect)). For players on the same Wi-Fi as the host, run `tools/serve_client.bat` and have them open the `http://192.168.x.x:8123/` address it prints, with the server address `192.168.x.x:38281`.

---

## About this repo

| Path | What it is |
|---|---|
| `client/` | The web client: a single `index.html` with no build step. GitHub Pages publishes it automatically on every push that changes it. |
| `apworld/`, `dist/` | The grid-aware fork of the Crossword world, as source and as the built `.apworld`. |
| `tools/` | The YAML maker, puzzle library and local web server. |

**Credits:** the Crossword world is by **jm771 (JHeard)**: https://github.com/jm771/apworld_crossword, MIT licensed. This fork adds one backward-compatible `grid` entry to slot data so clients can draw the puzzle; see [apworld/README.md](apworld/README.md). The web client and tools are new code. Tested with Archipelago 0.6.7 locally and 0.6.8 on archipelago.gg.
