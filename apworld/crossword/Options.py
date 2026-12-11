from dataclasses import dataclass

from Options import Choice, DeathLink, DefaultOnToggle, FreeText, OptionDict, PerGameCommonOptions, Range, TextChoice, Toggle

from .Items import EFFECT_TRAPS, LANGUAGE_TRAPS, TRAP_NAMES

class FilePath(FreeText):
    """
    Use this exact .puz crossword file instead of a library puzzle.
    The path is on the computer that generates the game.
    Use at most one of puz_file_path and puz_file_contents; leave both empty to use the library.
    """
    display_name = "Puzzle File Path"

class Base64FileContents(FreeText):
    """
    A .puz crossword embedded in the YAML (zlib-compressed, then base64).
    get_crossword.bat writes this for you; there's no need to fill it in by hand.
    Use at most one of puz_file_path and puz_file_contents; leave both empty to use the library.
    """
    display_name = "Puzzle File Contents"

# Options to over/under allocate how many cross letters are in the multiworld
class LetterAllocPercent(Range):
    """
    How many letters all the Cross Letter items fill in together, as a percent of the letters
    they can reveal (see cross_letter_generation).
    100: with every Cross Letter collected, every square is filled in.
    Lower means more solving yourself; 0 makes Cross Letters do nothing. Over 100 fills the grid sooner.
    With cross_letter_taper on, this total is spread from big early reveals down to 1 square each.
    """
    display_name = "Cross Letter Allocation Percent"
    default = 100
    range_start = 0
    range_end = 9999999

# What fraction of clues to start with available
class StartingPercent(Range):
    """
    Percent of clues open at the start of the game. At least one clue is always open.
    Example: 10 on a 76-clue daily puzzle opens 8 clues.
    """
    display_name = "Starting Percent"
    default = 10
    range_start = 1 #At least one clue is required
    range_end = 100

# Option to overallocate how many clues are in the multiworld
# (This applies to non-starting clues)
class ClueAllocPercent(Range):
    """
    How many clues all the Clue Unlock items open together, as a percent of the puzzle's clues
    (the starting clues count toward it).
    100: the last clue opens with the very last Clue Unlock.
    120: built-in slack, so every clue is open a few Clue Unlocks before the last one.
    Higher means each Clue Unlock opens more clues.
    """
    display_name = "Clue Allocation Percent"
    default = 120
    range_start = 100
    range_end = 9999999


# Fraction of item rewards that should be crossword clues (vs cross letters)
class ClueItemFraction(Range):
    """
    The puzzle has one location per clue and adds the same number of items to the multiworld.
    This is the percent of those items that are Clue Unlocks; the rest are Cross Letters.
    Clue Unlocks are progression (they gate the crossword); Cross Letters are useful.
    Lower means fewer, bigger unlocks. Example: 20 on a 76-clue puzzle makes 16 Clue Unlocks
    (about 5 clues each with clue_alloc_percent 120) and 60 Cross Letters.
    """
    display_name = "Clue Item Fraction"
    default = 20
    range_start = 1
    range_end = 100


class CrossLetterGeneration(Choice):
    """
    Which letters Cross Letter items can reveal.
    in_puzzle: only squares where an across and a down clue cross.
    all: any letter of any clue.
    In American-style grids every square is crossed, so these are the same; it only matters for
    British-style grids with unchecked squares.
    """
    display_name = "Cross Letter Generation"
    option_in_puzzle = 0
    option_all = 1
    default = 0


class CrossLetterTaper(DefaultOnToggle):
    """
    Cross Letters start big and shrink as you collect them, down to 1 square each for the last
    ones. Together they still fill the total set by cross_letter_alloc_percent.
    Example: a 15x15 daily with default options starts at about 6 squares per Cross Letter.
    Off: every Cross Letter reveals the same amount.
    Either way, Cross Letters avoid squares that would finish a word while any other square is
    left, even one you've already solved. A finished word sends its check, which could bring
    another Cross Letter, so late in the game they used to set off a chain that solved the rest.
    """
    display_name = "Cross Letter Taper"


class PuzzleSource(TextChoice):
    """
    Where the puzzle comes from when no puz_file_path or puz_file_contents is given:
    a random unplayed puzzle from the host's crossword library.
    any: any source in the library except your private NYT folders
    usa: USA Today (easier, like NYT Monday-Wednesday)
    beq: Brendan Emmett Quigley (harder, like NYT Thursday-Saturday)
    tny: The New Yorker (medium to hard; Mondays are the hardest)
    tnym: New Yorker Mini (5x5)
    grdq: Guardian Quick (13x13 British-style grid, straight clues, easy to medium)
    nyt: New York Times, from puzzles you downloaded with your own subscription (the default)
    nytm: New York Times Mini (5x5), from your own downloads like nyt
    Any other text picks from the library subfolder with that name.
    """
    display_name = "Puzzle Source"
    option_any = 0
    option_usa = 1
    option_beq = 2
    option_tnym = 3
    option_tny = 4
    option_grdq = 5
    option_nyt = 6
    option_nytm = 7
    default = 6


class PuzzleSize(Choice):
    """
    Size of the library puzzle. Only needed for sources with mixed sizes (any, usa, beq, tny, nyt):
    it's ignored for the mini-only sources (tnym, nytm), which always give a mini, and when
    puzzle_day is set, since the day decides the size.
    mini: up to 8 squares wide (about 10 clues)
    daily: 9-17 wide, the standard 15x15 (about 75 clues)
    big: 18+ wide, Sunday-size (about 140 clues)
    any: whatever comes up
    """
    display_name = "Puzzle Size"
    option_any = 0
    option_mini = 1
    option_daily = 2
    option_big = 3
    default = 2


class PuzzleDay(Choice):
    """
    Day of the week the library puzzle ran, for dated sources (nyt, nytm, usa, tny).
    NYT gets harder from Monday (easiest) to Saturday (hardest); Sunday is a 21x21
    at about Thursday level. Thursdays usually have a trick and are often unplayable, so
    there are fewer of them.
    When a day is set, puzzle_size is ignored (the day already decides the size).
    any: any day
    """
    display_name = "Puzzle Day"
    option_any = 0
    option_monday = 1
    option_tuesday = 2
    option_wednesday = 3
    option_thursday = 4
    option_friday = 5
    option_saturday = 6
    option_sunday = 7
    default = 0


class Gimmick(Toggle):
    """
    Force a gimmick puzzle: one with symbols (like - / : or &) or blank squares in the grid,
    typed with the Sym key. Works with puzzle_source, puzzle_size and puzzle_day.
    There are very few gimmick puzzles (about 20, all NYT so far), so use puzzle_source: nyt
    and keep the other filters loose, or generation may find none left.
    """
    display_name = "Gimmick Puzzle"


class CrosswordDeathLink(DeathLink):
    """
    Wrong answers cost lives (see death_link_lives). Run out and everyone with DeathLink dies.
    A word costs a life when it's completely filled in and wrong, and only for a spelling you
    haven't tried on that clue before. One letter costs at most one life, even if it completes two words.
    When someone else dies, one of your solved words is wiped and you have to type it in again.
    Its check stays sent, and your Cross Letters (blue) stay put.
    """


class DeathLinkLives(Range):
    """
    Wrong answers you can give before you send a DeathLink. Lives refill after each DeathLink you send.
    Only used with death_link on.
    """
    display_name = "Death Link Lives"
    default = 20
    range_start = 1
    range_end = 999


class TrapLink(Toggle):
    """
    Share traps with other TrapLink games. When you receive one of your own traps, other TrapLink
    players get it too (in their game's version). When they receive a trap whose name the crossword
    knows (Ice, Fog, Reverse, Confusion, Literature, Blind...), you get the matching crossword trap.
    """
    display_name = "Trap Link"


class TrapPercent(Range):
    """
    Percent of Cross Letter items that become traps instead. Each trap lasts one minute.
    Language traps put the clues in Spanish, German, French, Latin, Greek, Irish Gaelic,
    Portuguese or Italian (one language at a time). The others are Blackout (clues hidden),
    Scramble (keyboard shuffled), Fog (your typed letters blurred) and Reverse (clues written backwards).
    Which traps you get is set by trap_weights.
    The remaining Cross Letters still fill the whole grid between them.
    """
    display_name = "Trap Percent"
    default = 10
    range_start = 0
    range_end = 100


class TrapWeights(OptionDict):
    """
    How often each trap shows up among your traps. 0 removes a trap; a trap you leave out counts as 0.
    The default is 1 for each language trap and Blackout, and 2 for Scramble, Fog and Reverse.
    A trap set to 0 is also ignored when another game sends it to you over TrapLink.
    Examples:
      only Spanish:          trap_weights: {Spanish Trap: 1}
      no French or Italian:  set French Trap and Italian Trap to 0
    """
    display_name = "Trap Weights"
    valid_keys = TRAP_NAMES
    default = {**{name: 1 for name in LANGUAGE_TRAPS},
               **{name: 1 if name == "Blackout Trap" else 2 for name in EFFECT_TRAPS}}

    def __init__(self, value):
        bad = [f"{k}: {v}" for k, v in value.items() if not isinstance(v, int) or isinstance(v, bool) or v < 0]
        if bad:
            raise ValueError(f"trap_weights must be whole numbers of 0 or more, got {', '.join(bad)}")
        super().__init__(value)


@dataclass
class CrosswordOptions(PerGameCommonOptions):
    # Which puzzle: a random library puzzle by source/size, unless one of the two file options is set
    puzzle_source: PuzzleSource
    puzzle_size: PuzzleSize
    puzzle_day: PuzzleDay
    gimmick: Gimmick
    puz_file_path: FilePath
    puz_file_contents: Base64FileContents

    # How many clues at game start
    starting_percent: StartingPercent
    clue_item_fraction: ClueItemFraction
    clue_alloc_percent: ClueAllocPercent
    # Cross letter items added to the multi world are just the
    # letters crossed in the original puzzle, or all letters
    # (In an American style crossword all letters are crossed anyway)
    cross_letter_generation: CrossLetterGeneration
    # Can be over 100%
    cross_letter_alloc_percent: LetterAllocPercent
    cross_letter_taper: CrossLetterTaper

    # Multiworld links (handled by the web client) and traps in the item pool
    death_link: CrosswordDeathLink
    death_link_lives: DeathLinkLives
    trap_link: TrapLink
    trap_percent: TrapPercent
    trap_weights: TrapWeights
