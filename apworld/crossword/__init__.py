import base64
import dataclasses
from enum import Enum
import math
from pathlib import Path
import random
from typing import ClassVar, Optional, TextIO
import zlib

from BaseClasses import Item, ItemClassification, Region, Tutorial
import settings

from worlds.AutoWorld import WebWorld, World
from worlds.crossword.Types import Clue, CrossLetter, ParsedPuz, SlotData

from .Items import TRAP_NAMES, CrosswordItem, item_table
from .Locations import MAX_N_CLUES, CrosswordLocation, get_location_id, location_table, get_location_name

from .Options import CrosswordOptions
from .puz_parser import parse_puz, parse_grid_layout
from . import library

class CrosswordSettings(settings.Group):
    class LibraryPath(settings.OptionalUserFolderPath):
        """
        Folder of .puz crosswords (one subfolder per source, e.g. usa, beq) used when a
        Crossword YAML has no puzzle file. Fill it with get_crossword.bat stock.
        """

    library_path: LibraryPath = LibraryPath("crossword_library")

class CrosswordWeb(WebWorld):
    tutorials = [
        # Tutorial(
        #     "Multiworld Setup Guide",
        #     "A guide to setting up Crossword. This guide covers single-player, multiworld, and website.",
        #     "English",
        #     "setup_en.md",
        #     "setup/en",
        #     ["jm771"],
        # )
    ]

def get_vibes(hope, madness):
    sub_vibes = [6, 12, 3, 81, 23]
    product = 1
    for vibe in sub_vibes:
        product *= vibe
    return int(f"{math.pow(product, 1/len(sub_vibes)):.0f}") * (-1) ** madness

def parse_puz_for_rando(data: bytes) -> ParsedPuz:
    clue_map, letter_list = parse_puz(data)
    cross_letters = [CrossLetter(clueid, index, letter) for letter, locs in letter_list for clueid, index in locs]
    clues = [Clue(clueid.direction, clueid.number, clueinfo.clue, clueinfo.answer) for clueid, clueinfo in clue_map.items()]
    return ParsedPuz(clues, cross_letters)

def get_perc(a, b):
    return (a * b + 99) // 100

def taper_schedule(total: int, n: int) -> list[int]:
    """
    Letters revealed in all after each of n Cross Letters: a straight-line ramp from big down
    to 1 per item that adds up to total. Flat when there's 1 letter per item or fewer.
    """
    if n <= 0:
        return []
    mean = total / n
    first, last = (2 * mean - 1, 1) if mean > 1 and n > 1 else (mean, mean)
    step = (last - first) / (n - 1) if n > 1 else 0
    return [int(k * first + step * k * (k - 1) / 2 + 0.5) for k in range(1, n + 1)]

class CrosswordWorld(World):
    """
    Solve a Crossword puzzle!
    """

    game: str = "Crossword"
    options_dataclass = CrosswordOptions

    web = CrosswordWeb()

    item_name_to_id = {name: data.code for name, data in item_table.items()}
    item_name_groups = {"Traps": set(TRAP_NAMES)}

    location_name_to_id = location_table

    ap_world_version = "0.0.0"

    settings: ClassVar[CrosswordSettings]

    parsed_crossword: Optional[ParsedPuz]
    library_pick: Optional[str] = None   # library-relative path, marked played once generation succeeds

    def generate_early(self):
        options: CrosswordOptions = self.options
        if options.puz_file_path.value and options.puz_file_contents.value:
            raise Exception("provide at most one of puz_file_path or puz_file_contents")

        if options.puz_file_path.value:
            with open(options.puz_file_path.value, "rb") as f:
                data = f.read()
        elif options.puz_file_contents.value:
            compressed_data = base64.b64decode(options.puz_file_contents.value)
            data = zlib.decompress(compressed_data)
        else:
            library_dir = Path(self.settings.library_path.resolve())
            source = str(options.puzzle_source.current_key)
            size = options.puzzle_size.current_key
            day = options.puzzle_day.current_key
            path, self.library_pick = library.pick_puzzle(library_dir, source, size, self.random, day,
                                                          gimmick=bool(options.gimmick.value))
            data = path.read_bytes()


        self.puz_data = data
        self.parsed_crossword = parse_puz_for_rando(data)
        if options.cross_letter_generation.value == 1:
            all_cross_letters = [CrossLetter(clue.get_id(), i, letter) 
                                 for clue in self.parsed_crossword.clues
                                 for i, letter in enumerate(clue.answer)]
            self.parsed_crossword = dataclasses.replace(self.parsed_crossword, cross_letters=all_cross_letters)

        self.random.shuffle(self.parsed_crossword.clues)
        self.random.shuffle(self.parsed_crossword.cross_letters)
        # Gimmick squares: a blank needs no reveal; symbols are the theme, so they come last
        letters = [cl for cl in self.parsed_crossword.cross_letters if cl.value != ' ']
        letters.sort(key=lambda cl: not cl.value.isalnum())
        if options.cross_letter_taper.value:
            # Crossed squares are listed once per word; keep one entry per square, so the
            # last Cross Letters' single reveals always land on a new square
            _, letter_list = parse_puz(data)
            square_of = {loc: sq for sq, (_, locs) in enumerate(letter_list) for loc in locs}
            seen = set()
            unique = []
            for cl in letters:
                sq = square_of.get((cl.clue_id, cl.index), (cl.clue_id, cl.index))
                if sq not in seen:
                    seen.add(sq)
                    unique.append(cl)
            letters = unique
        self.parsed_crossword = dataclasses.replace(self.parsed_crossword, cross_letters=letters)

    def create_regions(self):        
        menu = Region("Menu", self.player, self.multiworld)

        # n_clues = len(self.parsed_crossword.clues)
    
        menu.locations = [CrosswordLocation(self.player, get_location_name(c.number, c.direction), get_location_id(c.number, c.direction), menu) for c in self.parsed_crossword.clues]
        n_starting = self.get_n_starting()

        n_clue_rewards, _ = self.get_reward_split()

        for i, loc in enumerate(menu.locations):
            if len(menu.locations) > n_starting:
                n_items_required = math.ceil((i - n_starting + 1) * n_clue_rewards / (len(menu.locations) - n_starting))
            else:
                n_items_required = 0
            loc.access_rule = lambda state, nitems=n_items_required: state.has("Clue Unlock", self.player, nitems) if n_items_required > 0 else lambda state: True
        
        # Change the victory location to an event and place the Victory item there.
        victory_location = CrosswordLocation(self.player, "VictoryLocation", None, menu)
        victory_location.place_locked_item(Item("Victory", ItemClassification.progression, None, self.player))
        victory_location.access_rule = lambda state, nitems=n_items_required: state.has("Clue Unlock", self.player, nitems)
        menu.locations += [victory_location]        
        self.multiworld.completion_condition[self.player] = lambda state: state.has("Victory", self.player)
        self.multiworld.regions += [menu]

    def get_reward_split(self):
        n_locations_for_items = len(self.parsed_crossword.clues)
        # Need to be able to put something other than clue unlock at victory location
        n_clue_locations = min(n_locations_for_items-1, max(1, get_perc(n_locations_for_items, self.options.clue_item_fraction.value)))
        n_cross_letter_locations = n_locations_for_items - n_clue_locations

        return n_clue_locations, n_cross_letter_locations

    def get_n_traps(self):
        # trap_percent of the Cross Letter items become traps (none if trap_weights removes every trap)
        if not any(self.trap_weights().values()):
            return 0
        _, n_cross_letter_locations = self.get_reward_split()
        return n_cross_letter_locations * self.options.trap_percent.value // 100

    def create_items(self):
        hope = 1
        vibes = get_vibes(hope, 7)

        n_clue_locations, n_cross_letter_locations = self.get_reward_split()
        n_traps = self.get_n_traps()

        self.multiworld.itempool += [self.create_item("Clue Unlock") for i in range (0 + vibes, n_clue_locations + vibes)]
        self.multiworld.itempool += [self.create_item("Cross Letter") for i in range (0, n_cross_letter_locations - n_traps)]
        self.multiworld.itempool += [self.create_item(name) for name in self.share_by_weight(self.trap_weights(), n_traps)]

    def trap_weights(self) -> dict:
        return {name: self.options.trap_weights.value.get(name, 0) for name in TRAP_NAMES}

    def share_by_weight(self, weights: dict, n: int) -> list:
        # n traps in proportion to their weights; leftover slots go to the largest remainders,
        # ties broken at random
        total = sum(weights.values())
        if not total or not n:
            return []
        exact = {name: n * w / total for name, w in weights.items() if w}
        counts = {name: int(x) for name, x in exact.items()}
        order = sorted(exact, key=lambda name: (exact[name] - counts[name], self.random.random()), reverse=True)
        for name in order[:n - sum(counts.values())]:
            counts[name] += 1
        return [name for name, c in counts.items() for _ in range(c)]

    def get_filler_item_name(self) -> str:
        return "Cross Letter"



    def create_item(self, name: str) -> Item:
        item_data = item_table[name]
        item = CrosswordItem(name, item_data.classification, item_data.code, self.player)
        return item


    def fill_slot_data(self):
        options: CrosswordOptions = self.options
        n_clue_locations, n_cross_letter_locations = self.get_reward_split()
        n_cross_letter_items = n_cross_letter_locations - self.get_n_traps()
        n_clue_unlocks = get_perc(len(self.parsed_crossword.clues), options.clue_alloc_percent.value) - self.get_n_starting()
        n_cross_letter_unlocks = get_perc(len(self.parsed_crossword.cross_letters), options.cross_letter_alloc_percent.value)

        clues_per_reward = (n_clue_unlocks / n_clue_locations) + 0.01
        # Traps take some Cross Letter slots; the rest still share every letter between them
        cross_letters_per_reward = (n_cross_letter_unlocks / n_cross_letter_items) + 0.01 \
            if n_cross_letter_items > 0 and options.clue_item_fraction < 100 else 0

        slot_dataclass = SlotData(self.get_n_starting(), clues_per_reward, cross_letters_per_reward, self.parsed_crossword.clues, self.parsed_crossword.cross_letters)

        def dictfactory(data):
            return { k: v.value if isinstance(v, Enum) else v for k, v in data}

        slot_data = dataclasses.asdict(slot_dataclass, dict_factory=dictfactory)
        # Grid shape so web clients can draw the real puzzle (extra key, older clients ignore it)
        slot_data["grid"] = parse_grid_layout(self.puz_data)
        # Letters revealed in all after each Cross Letter; clients without it use cross_letters_per_reward
        if options.cross_letter_taper.value and cross_letters_per_reward:
            slot_data["cross_letter_schedule"] = taper_schedule(n_cross_letter_unlocks, n_cross_letter_items)
        # DeathLink / TrapLink are run by the web client
        slot_data["death_link"] = bool(options.death_link.value)
        slot_data["death_link_lives"] = options.death_link_lives.value
        slot_data["trap_link"] = bool(options.trap_link.value)
        # Traps this player opted out of (weight 0) are also ignored when they arrive over TrapLink
        slot_data["traps_allowed"] = [name for name, w in self.trap_weights().items() if w > 0]
        return slot_data
    
    def generate_output(self, output_directory: str) -> None:
        # Only now is the seed certain to exist, so a failed generation doesn't use up the puzzle
        if self.library_pick:
            library.mark_played(Path(self.settings.library_path.resolve()), self.library_pick)

    def write_spoiler_header(self, spoiler_handle: TextIO) -> None:
        grid = parse_grid_layout(self.puz_data)
        source = f" (library: {self.library_pick})" if self.library_pick else ""
        spoiler_handle.write(f"Crossword puzzle:                {grid['title']}, "
                             f"{grid['width']}x{grid['height']}{source}\n")

    def get_n_starting(self):
        return max(1, get_perc(self.options.starting_percent.value, len(self.parsed_crossword.clues)))
    # def open_page(url):
    #     import webbrowser
    #     import re
    #     # Extract slot, pass, host, and port from the URL
    #     # URL format: archipelago://slot:pass@host:port
    #     match = re.match(r"archipelago://([^:]+):([^@]+)@([^:]+):(\d+)", url)
    #     if not match:
    #         raise ValueError("Invalid URL format")
        
    #     slot, password, host, port = match.groups()
    #     if password == "None":
    #         webbrowser.open(f"http://Crossword-ap.netlify.app/?hostport={host}:{port}&name={slot}")
    #     else:
    #         webbrowser.open(f"http://Crossword-ap.netlify.app/?hostport={host}:{port}&name={slot}&password={password}")

    # components.append(
    #     Component(
    #         "Crossword AutoLaunch",
    #         func=open_page,
    #         component_type=component_type.HIDDEN,
    #         supports_uri=True,
    #         game_name="Crossword"
    #     )
    # )