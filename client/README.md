# AP Crossword

A web client for the **Crossword** world in [Archipelago](https://archipelago.gg) multiworld randomizers. Play your crossword slot in any phone or desktop browser, live with everyone else in the multiworld. Nothing to install.

**Play:** https://1-800-thewolf.github.io/ap-crossword/

## How to play

1. Open the page and enter the room's server (e.g. `archipelago.gg:38281`), your slot name and the password, if any.
2. Solve the unlocked clues. Each solved clue sends a check to the multiworld.
3. **Clue Unlock** items from other players reveal more clues, and **Cross Letter** items fill in letters, shown in blue.
4. Solve every clue to complete your goal.

The **Feed** tab shows the room's item log and chat, and takes commands like `!hint Clue Unlock`. The **Hints** tab lists which of your clues hold hinted items and where your items are in other games; hinted clues get a corner flag on the grid.

Hatched squares belong only to clues that are still locked, but you can type anywhere: solve a locked clue from its crossings and its check is sent right away. To switch between Across and Down, tap the selected square again or tap the clue bar. ‹ › jump between open clues.

## Share a link that connects right away

```
https://1-800-thewolf.github.io/ap-crossword/?hostport=archipelago.gg:38281&name=SlotName
```

You can add `&password=...` if the room has one, but anyone with the link then sees it.

## Notes

- **Servers:** works with rooms hosted on archipelago.gg. A server on someone's own PC usually only offers plain `ws://` connections, which browsers block from an `https://` page.
- **Grid vs. clue cards:** you see the full grid when the game was generated with the grid-aware version of the Crossword apworld. With the original apworld, each clue appears as its own row of boxes instead.
- **Saved progress:** your letters are saved in this browser only. DeathLink lives, wiped words and waiting traps are saved on the Archipelago server.
- **Privacy:** nothing is sent anywhere except the Archipelago server you connect to. The one exception is the **language traps** (Spanish, German, French and so on), which send clue text (nothing else) to the free MyMemory translation service. Translations are cached in the browser.
- **DeathLink and traps:** if the slot has them turned on, wrong full words cost ❤ lives, received DeathLinks wipe a solved word for you to retype, and traps (eight languages, Blackout, Scramble, Fog, Reverse) last a minute each. See the main README for details.
- **Rebus squares:** tap **Rebus** (Esc on a keyboard) and type every letter, or just the first one.
- **Symbol and blank squares:** tap **Sym** and type the symbol; leave a blank square empty.
- **Accented letters** (`Ñ`, `É`...): type the plain letter.
- **Clue formatting:** italics, bold, underline, strikethrough, superscript and subscript are shown; any other markup appears as plain text.
- **Shaded squares:** NYT's gray squares are shaded (from the `shaded` list in the grid slot data); circled squares stay circled.
