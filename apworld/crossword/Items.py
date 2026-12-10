import typing


from BaseClasses import Item, ItemClassification
from typing import Optional

class ItemData(typing.NamedTuple):
    code: typing.Optional[int]
    classification: ItemClassification

class CrosswordItem(Item):
    game: str = "Crossword"
    
    def __init__(self, name: str, classification: ItemClassification, code: Optional[int], player: int):
        self.name = name
        self.classification = classification
        self.player = player
        self.code = code
        self.location = None


# Ids follow list order from 3; the web client knows these numbers, so only ever append
TRAP_NAMES = ["Spanish Trap", "Blackout Trap", "Scramble Trap", "Fog Trap", "Reverse Trap",
              "German Trap", "French Trap", "Latin Trap", "Greek Trap", "Gaelic Trap",
              "Portuguese Trap", "Italian Trap"]
LANGUAGE_TRAPS = ["Spanish Trap", "German Trap", "French Trap", "Latin Trap", "Greek Trap",
                  "Gaelic Trap", "Portuguese Trap", "Italian Trap"]
EFFECT_TRAPS = [name for name in TRAP_NAMES if name not in LANGUAGE_TRAPS]

item_table = {
    "Clue Unlock": ItemData(1, ItemClassification.progression),
    "Cross Letter": ItemData(2, ItemClassification.useful),
    **{name: ItemData(3 + i, ItemClassification.trap) for i, name in enumerate(TRAP_NAMES)},
}
