from .Types import ClueId, ClueInfo, CrossLetter, Direction, ParsedPuz


def parse_grid_layout(data: bytes) -> dict:
    """
    Grid shape of a .puz file, without the solution letters.

    Returns a dict with width, height, layout (one string per row, '#' = black square,
    '-' = letter square), circles and shaded (indices of circled / gray squares), rebus
    and title/author.
    """
    width = data[0x2C]
    height = data[0x2D]
    grid_size = width * height
    solution = data[0x34:0x34 + grid_size].decode('latin-1')
    layout = ["".join('#' if ch == '.' else '-' for ch in solution[row * width:(row + 1) * width])
              for row in range(height)]

    strings_offset = 0x34 + 2 * grid_size
    title, author = (s.decode('latin-1') for s in data[strings_offset:].split(b'\0', 2)[:2])

    sections = parse_sections(data, strings_offset)
    # GEXT holds per-square markup; 0x80 marks a circled square. Our NYT downloads add SHAD
    # (1 = gray shaded square); those squares are also circled for apps that don't know SHAD.
    markup = sections.get(b'GEXT', b'')[:grid_size]
    shaded_flags = sections.get(b'SHAD', b'')[:grid_size]
    shaded = [i for i, flag in enumerate(shaded_flags) if flag]
    circles = [i for i, flags in enumerate(markup) if flags & 0x80 and i not in set(shaded)]

    return {"width": width, "height": height, "layout": layout, "circles": circles, "shaded": shaded,
            "rebus": parse_rebus(sections, grid_size),
            "title": title, "author": author}


def parse_sections(data: bytes, strings_offset: int) -> dict[bytes, bytes]:
    """
    The extra sections after a .puz's strings ({b'GEXT': data, ...}). Each is a 4-byte name,
    2-byte length, 2-byte checksum, the data and a 0. Walking them, rather than searching for
    a name, can't be fooled by clue text like "SHAD".
    """
    n_clues = int.from_bytes(data[0x2E:0x30], 'little')
    pos = strings_offset
    for _ in range(3 + n_clues + 1):   # title, author, copyright, clues, notes
        end = data.find(b'\0', pos)
        if end == -1:
            return {}
        pos = end + 1
    sections = {}
    while pos + 8 <= len(data):
        name, length = data[pos:pos + 4], int.from_bytes(data[pos + 4:pos + 6], 'little')
        if not name.isalpha() or pos + 8 + length > len(data):
            break
        sections[name] = data[pos + 8:pos + 8 + length]
        pos += 8 + length + 1
    return sections


def parse_rebus(sections: dict[bytes, bytes], grid_size: int) -> dict[int, str]:
    """
    Squares holding more than one letter, as {square index: full answer, e.g. "HEART"}.

    GRBS gives each square a byte: 0 for a normal square, else 1 + its key in RTBL, which
    reads like " 0:HEART; 1:CLUB;". The solution grid and clue answers keep only the first
    letter, so everything else (items, cross letters, older clients) works unchanged.
    """
    if b'GRBS' not in sections or b'RTBL' not in sections:
        return {}
    table = {}
    for entry in sections[b'RTBL'].decode('latin-1').split(';'):
        key, sep, value = entry.partition(':')
        value = value.strip().upper()
        if sep and key.strip().isdigit() and value:
            table[int(key)] = value
    squares = sections[b'GRBS'][:grid_size]
    return {i: table[v - 1] for i, v in enumerate(squares) if v and v - 1 in table}


def parse_puz(data: bytes) -> tuple[dict[ClueId, ClueInfo], list[tuple[str, list[tuple[ClueId, int]]]]]:
    """
    Parse a .puz file.

    Args:
        data: The binary contents of a .puz file

    Returns:
        A tuple containing:
        - dict mapping ClueId to ClueInfo (with clue text and answer)
        - list of letters in the grid, each with their ClueId(s) and position in answer
    """
    # Parse header
    width = data[0x2C]
    height = data[0x2D]

    # Parse solution grid (starts at offset 0x34 = 52)
    grid_size = width * height
    solution_offset = 0x34
    # latin-1: some grids have accented letters like Ñ (the client accepts the plain letter too)
    solution = data[solution_offset:solution_offset + grid_size].decode('latin-1')

    # Skip player state grid (same size as solution)
    strings_offset = solution_offset + 2 * grid_size

    # Parse null-terminated strings
    def read_string(offset):
        end = offset
        while data[end] != 0:
            end += 1
        # Technically is the valid one but I've seen both in the wild and would like to try to have support
        try:
            return data[offset:end].decode('utf-8'), end + 1
        except:
            return data[offset:end].decode('latin-1'), end + 1

    # Read title, author, copyright
    title, strings_offset = read_string(strings_offset)
    author, strings_offset = read_string(strings_offset)
    copyright_text, strings_offset = read_string(strings_offset)

    # Read exactly as many clue strings as the header says (an empty clue is still a clue)
    n_header = int.from_bytes(data[0x2E:0x30], 'little')
    clue_strings = []
    for _ in range(n_header):
        if strings_offset >= len(data):
            break
        clue, strings_offset = read_string(strings_offset)
        clue_strings.append(clue)

    # Build grid numbering and clue mapping
    # Create grid as 2D array for easier navigation
    grid = []
    for row in range(height):
        grid.append(list(solution[row * width:(row + 1) * width]))

    # Number the grid cells
    cell_numbers = [[0] * width for _ in range(height)]
    clue_number = 1

    for row in range(height):
        for col in range(width):
            if grid[row][col] != '.':
                # A cell gets a number if:
                # 1. It's the start of an across word (cell to left is black/edge and cell to right exists and is not black)
                # 2. It's the start of a down word (cell above is black/edge and cell below exists and is not black)

                is_across_start = False
                is_down_start = False

                # Check across - needs to be start of word (nothing to left or black to left)
                # AND have at least one more letter to the right
                if (col == 0 or grid[row][col - 1] == '.') and (col < width - 1 and grid[row][col + 1] != '.'):
                    is_across_start = True

                # Check down - needs to be start of word (nothing above or black above)
                # AND have at least one more letter below
                if (row == 0 or grid[row - 1][col] == '.') and (row < height - 1 and grid[row + 1][col] != '.'):
                    is_down_start = True

                if is_across_start or is_down_start:
                    cell_numbers[row][col] = clue_number
                    clue_number += 1

    # Build clue map and extract answers
    # Clues are stored in the file by clue number order, with across before down for each number
    clue_map = {}

    # First, collect all numbered cells with their answers
    number_info = {}  # number -> {'across': answer or None, 'down': answer or None}

    for row in range(height):
        for col in range(width):
            num = cell_numbers[row][col]
            if num > 0:
                if num not in number_info:
                    number_info[num] = {'across': None, 'down': None}

                # Check if this starts an across clue
                if (col == 0 or grid[row][col - 1] == '.') and col < width - 1 and grid[row][col + 1] != '.':
                    answer = ""
                    c = col
                    while c < width and grid[row][c] != '.':
                        answer += grid[row][c]
                        c += 1
                    number_info[num]['across'] = answer

                # Check if this starts a down clue
                if (row == 0 or grid[row - 1][col] == '.') and row < height - 1 and grid[row + 1][col] != '.':
                    answer = ""
                    r = row
                    while r < height and grid[r][col] != '.':
                        answer += grid[r][col]
                        r += 1
                    number_info[num]['down'] = answer

    # A mismatch (e.g. a zigzag entry) would silently pair clues with the wrong answers
    n_words = sum((info['across'] is not None) + (info['down'] is not None) for info in number_info.values())
    if n_header != n_words or len(clue_strings) < n_words:
        raise ValueError(f"This .puz has {n_header} clues for {n_words} words; it can't be played")

    # Now match clues to answers in order
    clue_idx = 0
    for num in sorted(number_info.keys()):
        # Across clue comes first for this number (if it exists)
        if number_info[num]['across'] is not None:
            if clue_idx < len(clue_strings):
                clue_id = ClueId(Direction.ACROSS, num)
                clue_map[clue_id] = ClueInfo(clue_strings[clue_idx], number_info[num]['across'])
                clue_idx += 1

        # Down clue comes second for this number (if it exists)
        if number_info[num]['down'] is not None:
            if clue_idx < len(clue_strings):
                clue_id = ClueId(Direction.DOWN, num)
                clue_map[clue_id] = ClueInfo(clue_strings[clue_idx], number_info[num]['down'])
                clue_idx += 1

    # Build letter list with clue associations
    letter_list = []

    for row in range(height):
        for col in range(width):
            if grid[row][col] != '.':
                letter = grid[row][col]
                associations = []

                # Find across clue for this cell
                # Trace back to find the start of the across word
                start_col = col
                while start_col > 0 and grid[row][start_col - 1] != '.':
                    start_col -= 1

                # Check if this is part of an across word
                if (start_col < width - 1 and grid[row][start_col + 1] != '.') or \
                   (start_col == col and col < width - 1 and grid[row][col + 1] != '.') or \
                   (start_col < col):
                    # Find the clue number for this across word
                    across_num = cell_numbers[row][start_col]
                    if across_num > 0:
                        position_in_word = col - start_col
                        clue_id = ClueId(Direction.ACROSS, across_num)
                        associations.append((clue_id, position_in_word))

                # Find down clue for this cell
                # Trace up to find the start of the down word
                start_row = row
                while start_row > 0 and grid[start_row - 1][col] != '.':
                    start_row -= 1

                # Check if this is part of a down word
                if (start_row < height - 1 and grid[start_row + 1][col] != '.') or \
                   (start_row == row and row < height - 1 and grid[row + 1][col] != '.') or \
                   (start_row < row):
                    # Find the clue number for this down word
                    down_num = cell_numbers[start_row][col]
                    if down_num > 0:
                        position_in_word = row - start_row
                        clue_id = ClueId(Direction.DOWN, down_num)
                        associations.append((clue_id, position_in_word))

                letter_list.append((letter, associations))

    return clue_map, letter_list
