"""
Local library of .puz files for pick-up-and-go Crossword games.

Bulk sources are limited to sites whose robots.txt allows automated downloads:
  usa  USA Today daily (archive back to 2010, easier, Mon-Wed NYT level)
  beq  Brendan Emmett Quigley (~1,930 puzzles from 2008 on, harder, Thu-Sat NYT level)
  tny  New Yorker (15x15, archive back to 2018, medium to hard; Mondays hardest)
  tnym New Yorker Mini (5x5 minis, archive back to 2024)
  grdq Guardian Quick (13x13 British-style, straight clues, numbered archive back to ~2000)
Downloads are spaced out (POLITE_DELAY) and never repeated.

Private sources are never bulk-stocked and never picked by "any". They fill only from
puzzles downloaded one at a time with your own subscription (get_crossword.py nyt):
  nyt  New York Times
  nytm New York Times Mini
"""
import datetime
import json
import random
import re
import time
import urllib.parse
from pathlib import Path

LIBRARY = Path(__file__).resolve().parent.parent / "library"
PLAYED_FILE = LIBRARY / "played.json"
POLITE_DELAY = 1.0
USER_AGENT = "Mozilla/5.0 (compatible; ap-crossword-library/1.0)"

SOURCES = {
    "usa": "USA Today",
    "beq": "Brendan Emmett Quigley",
    "tny": "New Yorker",
    "tnym": "New Yorker Mini",
    "grdq": "Guardian Quick",
    "nyt": "New York Times",
    "nytm": "New York Times Mini",
}
# Personal-subscription puzzles: kept out of bulk stocking and out of "any" picks
PRIVATE_SOURCES = {"nyt", "nytm"}
STOCK_SOURCES = [s for s in SOURCES if s not in PRIVATE_SOURCES]
# Sources that only have minis, so a size filter doesn't need to say so too
MINI_SOURCES = {"tnym", "nytm"}
SIZES = {"mini": (0, 8), "daily": (9, 17), "big": (18, 99)}
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

BEQ_SITE = "https://brendanemmettquigley.com"
# Dated xword-dl sources: walk back day by day until this date or a long run of missing days
DATED_OLDEST = {"usa": datetime.date(2010, 1, 1), "tny": datetime.date(2018, 1, 1),
                "tnym": datetime.date(2023, 1, 1)}
GUARDIAN_QUICK_OLDEST = 9000   # numbered archive; #10,000 was 2002


# ---------- validation ----------

GIMMICK_CHARS = set(" -/,#!?*=:;()&'\"+@$%")


def check_puz(data: bytes) -> str | None:
    """Return why a .puz can't be played in the Crossword world, or None if it's fine."""
    if len(data) < 0x34 or data[2:14] != b"ACROSS&DOWN\0":
        return "not a .puz file"
    width, height = data[0x2C], data[0x2D]
    n_clues = int.from_bytes(data[0x2E:0x30], "little")
    if not (3 <= width <= 30 and 3 <= height <= 30):
        return f"odd size {width}x{height}"
    solution = data[0x34:0x34 + width * height].decode("latin-1")
    # Gimmick squares (symbols like - / : or a blank) are typed in like letters
    if any(not (ch == "." or ch.isalnum() or ch in GIMMICK_CHARS) for ch in solution):
        return "unusual grid (diagramless or special squares)"
    # Same numbering rule as the apworld's puz_parser: every word needs exactly one clue
    open_ = lambda r, c: 0 <= r < height and 0 <= c < width and solution[r * width + c] != "."
    words = sum((not open_(r, c - 1) and open_(r, c + 1)) + (not open_(r - 1, c) and open_(r + 1, c))
                for r in range(height) for c in range(width) if open_(r, c))
    if words != n_clues:
        return f"{n_clues} clues for {words} words"
    return None


def size_of(path: Path) -> str:
    with open(path, "rb") as f:
        f.seek(0x2C)
        width = f.read(1)[0]
    return next(name for name, (lo, hi) in SIZES.items() if lo <= width <= hi)


def save_if_playable(data: bytes, path: Path) -> bool:
    problem = check_puz(data)
    if problem:
        print(f"  skip {path.name}: {problem}")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return True


def save_private(data: bytes, source: str, date: str, replace: bool = False) -> Path | None:
    """Keep a subscription download (nyt, nytm) in the library. None if unplayable.
    replace: overwrite a saved copy (a fresh download, e.g. with clue formatting)."""
    path = LIBRARY / source / f"{source}-{date}.puz"
    if path.exists() and not replace:
        return path
    return path if save_if_playable(data, path) else None


# ---------- bulk stocking ----------

def _add_request_timeouts(seconds: int = 30):
    # xword-dl's requests have no timeout, so one stalled connection can hang a stock run forever
    import requests
    original = requests.Session.request
    if getattr(original, "_has_default_timeout", False):
        return

    def request(self, method, url, **kwargs):
        kwargs.setdefault("timeout", seconds)
        return original(self, method, url, **kwargs)

    request._has_default_timeout = True
    requests.Session.request = request


def stock(source: str, count: int | None):
    """Download up to `count` new puzzles from `source` (None = everything available)."""
    if source in PRIVATE_SOURCES:
        print(f"Skipping {SOURCES[source]}: it isn't bulk-stocked. Download those one at a time"
              f" with get_crossword.py {source} --date YYYY-MM-DD --keep")
        return
    _add_request_timeouts()
    import clue_format
    clue_format.install()   # keep italics and other clue formatting
    puzzles = {"beq": _stock_beq, "grdq": _stock_guardian_quick}.get(source, lambda: _stock_by_date(source))()
    print(f"Stocking {SOURCES[source]} ({'all' if count is None else count} new puzzles). Ctrl+C stops safely.")
    got = 0
    try:
        for name in puzzles:
            got += 1
            print(f"  [{got}] {name}", flush=True)
            if count is not None and got >= count:
                break
    except KeyboardInterrupt:
        print("  stopped.")
    print(f"Added {got} {SOURCES[source]} puzzles. Library now has {len(all_puzzles())}.")


def _stock_guardian_quick():
    # Guardian puzzles are numbered rather than dated; walk down from the latest number
    from xword_dl import by_keyword, by_url

    folder = LIBRARY / "grdq"
    latest, _ = by_keyword("grdq")
    number = int(re.sub(r"\D", "", latest.title))
    misses = 0
    while number >= GUARDIAN_QUICK_OLDEST and misses < 30:
        path = folder / f"grdq-{number}.puz"
        if not path.exists():
            try:
                puzzle, _ = by_url(f"https://www.theguardian.com/crosswords/quick/{number}")
                misses = 0
                if save_if_playable(puzzle.tobytes(), path):
                    yield path.name
            except Exception as e:
                misses += 1
                print(f"  #{number}: {str(e)[:80]}")
            time.sleep(POLITE_DELAY)
        number -= 1


def _stock_by_date(source: str):
    from xword_dl import by_keyword
    from xword_dl.util import XWordDLException

    folder = LIBRARY / source
    day = datetime.date.today()
    misses = 0
    while day >= DATED_OLDEST[source] and misses < 30:
        path = folder / f"{source}-{day.isoformat()}.puz"
        if not path.exists():
            try:
                puzzle, _ = by_keyword(source, date=day.isoformat())
                misses = 0
                if save_if_playable(puzzle.tobytes(), path):
                    yield path.name
            except Exception as e:
                # No puzzle that day (or a network hiccup a later run fills in);
                # a long run of misses means the archive ended
                misses += 1
                if not isinstance(e, XWordDLException):
                    print(f"  {day}: {e}")
            time.sleep(POLITE_DELAY)
        day -= datetime.timedelta(days=1)


def _stock_beq():
    import requests

    folder = LIBRARY / "beq"
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    page = 1
    dead_links = 0   # a long run of missing files means the archive is exhausted
    while dead_links < 20:
        res = session.get(f"{BEQ_SITE}/wp-json/wp/v2/posts",
                          params={"per_page": 10, "page": page, "_fields": "date,title,content"}, timeout=30)
        try:
            posts = res.json()
        except ValueError:
            break
        if not isinstance(posts, list) or not posts:
            break   # past the last page
        for post in posts:
            link = re.search(r'href="(?!/solve)([^"]+\.puz)"', post["content"]["rendered"])
            if not link:
                continue
            number = re.search(r"#\s*(\d+)", post["title"]["rendered"])
            path = folder / f"beq-{number.group(1) if number else post['date'][:10]}.puz"
            if path.exists():
                continue
            puz = session.get(urllib.parse.urljoin(BEQ_SITE, link.group(1)), timeout=30)
            time.sleep(POLITE_DELAY)
            if not puz.ok:
                dead_links += 1
                continue
            dead_links = 0
            if save_if_playable(puz.content, path):
                yield path.name
        page += 1
        time.sleep(POLITE_DELAY)


# ---------- picking ----------

def all_puzzles() -> list[Path]:
    return sorted(LIBRARY.glob("*/*.puz"))


def load_played() -> set[str]:
    try:
        return set(json.loads(PLAYED_FILE.read_text()))
    except (OSError, ValueError):
        return set()


def mark_played(path: Path):
    played = load_played() | {path.relative_to(LIBRARY).as_posix()}
    PLAYED_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = PLAYED_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(played), indent=0))
    tmp.replace(PLAYED_FILE)   # atomic, so a generate running at the same time never sees half a file


def day_of(path: Path) -> str | None:
    """Weekday from a dated file name like nyt-2024-05-01.puz, or None if undated."""
    m = re.search(r"(\d{4}-\d{2}-\d{2})\.puz$", path.name)
    try:
        return DAYS[datetime.date.fromisoformat(m.group(1)).weekday()] if m else None
    except ValueError:
        return None


def pick_random(source: str | None = None, size: str | None = None, day: str | None = None) -> Path | None:
    """A specific day replaces the size filter, since the day already decides the size."""
    played = load_played()
    if day or source in MINI_SOURCES:
        size = None
    candidates = [p for p in all_puzzles()
                  if p.relative_to(LIBRARY).as_posix() not in played
                  and (p.parent.name == source if source else p.parent.name not in PRIVATE_SOURCES)
                  and (not size or size_of(p) == size)
                  and (not day or day_of(p) == day)]
    return random.choice(candidates) if candidates else None


def summary() -> str:
    played = load_played()
    parts = []
    for source, name in SOURCES.items():
        files = list((LIBRARY / source).glob("*.puz"))
        if source in PRIVATE_SOURCES and not files:
            continue
        fresh = sum(1 for p in files if p.relative_to(LIBRARY).as_posix() not in played)
        parts.append(f"{name}: {fresh} unplayed / {len(files)}")
    return "; ".join(parts)
