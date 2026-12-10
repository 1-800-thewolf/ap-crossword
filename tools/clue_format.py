"""
Keep clue formatting (italics, bold, superscript...) and NYT shaded squares when xword-dl
saves a .puz.

Out of the box xword-dl loses it: NYT clues come from the JSON's "plain" text, and other
outlets' HTML goes through html2text, which turns <i>word</i> into _word_. Some puzzles
need it (a Thursday where every italic clue is read backwards), so install() patches
xword-dl to keep a small set of tags in the clue text instead:

    <i> <b> <u> <s> <sup> <sub>     (em/strong/strike/del become i/b/s)

Anything else is dropped but its text kept. A clue with no formatting is saved as plain
text, exactly as before. The web client shows these tags and nothing else.
"""
import html
import re
from html.parser import HTMLParser

KEEP = {"i", "b", "u", "s", "sup", "sub"}
SHADED = b"SHAD"   # .puz section for NYT's gray shaded squares (read by the apworld's puz_parser)
ALIASES = {"em": "i", "strong": "b", "strike": "s", "del": "s", "ins": "u"}


class _Cleaner(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.open: list[str] = []

    def handle_starttag(self, tag, attrs):
        tag = ALIASES.get(tag, tag)
        if tag == "br":
            self.out.append(" ")
        elif tag in KEEP:
            self.out.append(f"<{tag}>")
            self.open.append(tag)

    def handle_endtag(self, tag):
        tag = ALIASES.get(tag, tag)
        if tag in self.open:
            # Close anything left open inside it, so the result is always well nested
            while self.open:
                inner = self.open.pop()
                self.out.append(f"</{inner}>")
                if inner == tag:
                    break

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))

    def result(self) -> str:
        self.close()
        return "".join(self.out) + "".join(f"</{t}>" for t in reversed(self.open))


def clean_clue(text: str) -> str:
    """Clue text for a .puz: kept tags as HTML, otherwise plain text (latin-1)."""
    from unidecode import unidecode
    import emoji

    cleaner = _Cleaner()
    cleaner.feed(text or "")
    out = re.sub(r"\s+", " ", cleaner.result()).strip()
    out = re.sub(r"<(\w+)>(\s*)</\1>", r"\2", out)   # empty tags
    if not re.search(r"</?(?:%s)>" % "|".join(KEEP), out):
        out = html.unescape(out)   # nothing kept: plain text, as xword-dl always saved it
    # .puz text is latin-1: keep what fits (é, ñ...), spell out the rest (curly quotes, Φ)
    out = emoji.demojize(out)
    return "".join(ch if ord(ch) < 256 else unidecode(ch) for ch in out).strip()


def install():
    """Patch xword-dl (in this process) to keep clue formatting. Safe to call twice."""
    from xword_dl.downloader import basedownloader
    from xword_dl.downloader.newyorktimesdownloader import NewYorkTimesDownloader

    if getattr(basedownloader.sanitize_for_puzfile, "_keeps_formatting", False):
        return
    original_sanitize = basedownloader.sanitize_for_puzfile

    def sanitize_for_puzfile(puzzle, preserve_html=False):
        raw = list(puzzle.clues)
        puzzle = original_sanitize(puzzle, preserve_html)
        puzzle.clues = [clean_clue(c) for c in raw]
        return puzzle

    sanitize_for_puzfile._keeps_formatting = True
    basedownloader.sanitize_for_puzfile = sanitize_for_puzfile

    original_parse = NewYorkTimesDownloader.parse_xword

    def parse_xword(self, xw_data):
        puzzle = original_parse(self, xw_data)
        # The original sorted this list in place, in the same order it read the clues
        clues = xw_data["body"][0]["clues"]
        # NYT's plain text leaves out emoji (decoration like 🚫🚫🚫), so do the same rather than
        # spelling them out as :prohibited:
        import emoji
        puzzle.clues = [emoji.replace_emoji(c["text"][0].get("formatted") or c["text"][0].get("plain") or "", "")
                        for c in clues]
        # NYT cell type 2 is a circle, 3 a gray shaded square. .puz only has circles (GEXT), so
        # xword-dl circles both; a SHAD section (one byte per square, 1 = shaded) says which
        # are really shaded. Other apps skip the unknown section and still show a circle.
        shaded = bytes(1 if cell and cell.get("type") == 3 else 0 for cell in xw_data["body"][0]["cells"])
        if any(shaded):
            puzzle.extensions[SHADED] = shaded
            puzzle._extensions_order.append(SHADED)
        return puzzle

    NewYorkTimesDownloader.parse_xword = parse_xword
