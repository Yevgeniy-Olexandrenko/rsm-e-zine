"""Text Maker texts (articles of the magazine), see tools/FORMATS.md, section 4.1.

to_html() makes the page of an article: an HTML file that shows the text as
the viewer of 3BiT (RSMView.H) prints it, with the three fonts of the
magazine, colours and sprites, and keeps the text itself in UTF-8 for
reading, selection and search. screen_lines() is the part of the viewer that
turns the text into screen lines; the page draws them (textmaker.html).

    python tools/scripts/textmaker.py text... [--sprites file] [--extra file]
                                      [--font file] [--title title] [-o page.html]

writes next to each text its page: name.html (the last extension is
replaced). Sprites are the file with the same name and the extension .spr,
.$ or .$pr, the additional text (where the code #03 leads) — the one with
the extension .add, if there are such files; --sprites and --extra give
them for a single text. The font is FntNabor.C of 3BiT #01 from assets/.
A folder with two or more pages then gets index.html: a menu of the pages
on the left, the chosen article on the right (index_html(), template
textmaker_index.html). extract.py writes the pages of the articles of an
image and their index (by the menu of the magazine) itself.

to_readable() is the cleaned plain copy of a text (name.utf8.txt); extract.py
uses it for the plain texts of the disk, which are not articles.
"""

import argparse
import base64
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, 'textmaker.html')
INDEX_TEMPLATE = os.path.join(HERE, 'textmaker_index.html')
DEFAULT_FONT = os.path.join(ROOT, 'assets', '2005-release', '3bitdata.hrp', 'code', 'FntNabor.C')
FONT_SIZE = 3 * 2048
# Parts of the viewer drawn around the text: the buttons of its rows 0-1 and
# its bottom line (row 23), INCBIN in mMAIN!.H and RSMView.H.
BUTTONS = os.path.join(ROOT, 'sources', 'restored', 'Buttons.C')
BUTTONS_SIZE = 6 * 32
STATUS = os.path.join(ROOT, 'sources', 'restored', '4bitspr1.C')
STATUS_SIZE = 8 * 32 + 32
FRAME = os.path.join(ROOT, 'sources', 'restored', 'menu2.C')    # frame of the windows
FRAME_SIZE = 4 * 72 + 4 * 8
# Ticker of the bottom line (in the magazine: music and the keys of the shell).
TICKER = ('%(title)s. %(source)s. Листание: колесо мыши, курсорные клавиши, '
          'PgUp/PgDn, кнопки вверху. C - цвет текста, +/- - масштаб.   ')
READABLE_SUFFIX = '.utf8.txt'
PAGE_SUFFIX = '.html'
INDEX_NAME = 'index.html'
PAGE_GENERATOR = '<meta name="generator" content="tools/scripts/textmaker.py">'
INDEX_GENERATOR = 'tools/scripts/textmaker.py index'
INDEX_ATTR = 0x46     # menu title: bright yellow, as the title of the window "Содержание"
# Main page of the site: the exit button of an article leads there.
HOME_PAGE = os.path.join(ROOT, 'index.html')
SPRITE_EXTENSIONS = ('.spr', '.$', '.$pr')
EXTRA_EXTENSIONS = ('.add',)

# Control codes and the number of argument bytes after them.
FONT32, FONT64, EXTRA = 0x01, 0x02, 0x03
ATTR, SPRITE = 0x10, 0x18
CODE_ARGS = {
    FONT32: 0,  # line in the 8x8 font, 32 columns
    FONT64: 0,  # line in the 4x8 font, 64 columns
    EXTRA: 0,   # switch to the additional text (RSM extension)
    ATTR: 1,    # #10 n: attribute
    SPRITE: 2,  # #18 n x: sprite
}
CR, LF, END = 0x0D, 0x0A, 0x00
SPRITE_FF = 13      # sprite 13 is written as #FF
GLOBAL = 0x04       # attribute "global colour" (G_T_Col), replaced by G_V_Col

# Glyphs of the magazine font that differ from CP866.
GLYPHS = {0x7F: '©'}   # (c)

# Characters of the page for the bytes 0..255: CP866 and the glyphs above;
# #FF (an empty glyph, no-break space) is U+00A0 as in CP866; bytes below
# #20 are printed by the viewer as glyphs, here they get the CP437 symbols.
# Each byte has its own character, so the page turns the text back into
# bytes to draw it.
CHARMAP = ('␀☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼'
           + ''.join(GLYPHS.get(c) or bytes([c]).decode('cp866') for c in range(0x20, 0x100)))
assert len(set(CHARMAP)) == 256

# The viewer (RSMView.H, PR_Line).
LINE_BUF = 64       # LineBuf: characters of a line
ATTR_COLS = 32      # ATTRBuf
# Virtual column (character) -> attribute cell, ATTR_42 / ATTR_32 / ATTR_64.
ATTR_TABLES = {
    42: (0, 1, 2, 2, 3, 4, 5, 5, 6, 7, 8, 8, 9, 10, 11, 11,
         12, 13, 14, 14, 15, 16, 17, 17, 18, 19, 20, 20, 21, 22, 23, 23,
         24, 25, 26, 26, 27, 28, 29, 29, 30, 31),
    32: tuple(range(32)),
    64: tuple(c // 2 for c in range(64)),
}


class Line:
    """A screen line: font (42, 32 or 64 columns), LineBuf (64 bytes),
    attributes of the 32 cells (GLOBAL = the global colour), sprite
    (number, column from 1) or None."""

    def __init__(self, mode, codes, attrs, sprite):
        self.mode = mode
        self.codes = bytes(codes)
        self.attrs = tuple(attrs)
        self.sprite = sprite

    @property
    def text(self):
        """The visible characters, without the spaces at the end."""
        return ''.join(CHARMAP[c] for c in self.codes[:self.mode]).rstrip(' ')


def line_starts(data):
    """Offsets of the lines, as the viewer builds its table (MK_Ln_A), and
    whether the text ends with #03.

    A line starts at the text and after each CR outside the arguments of
    codes. At #00 the viewer overwrites the last start with the end marker,
    so what follows the last CR is not a line. At #03 it puts the start of
    the additional text in place of the last start and goes on there.
    """
    starts, i = [0], 0
    while i < len(data):
        c = data[i]
        if c in (END, EXTRA):
            return starts[:-1], c == EXTRA
        if c in (ATTR, SPRITE):
            i += 1 + CODE_ARGS[c]
            continue
        i += 1
        if c == CR:
            starts.append(i)
    return starts[:-1], False


def screen_line(data, i, attr_buf):
    """One line from offset i, as PR_Line forms it.

    attr_buf is the 32 cells kept from the previous line: a font code in the
    middle of a line changes the column table, and cells the new table skips
    keep the old colour.
    """
    codes = bytearray()
    mode, table = 42, ATTR_TABLES[42]
    colour, column, sprite = GLOBAL, 0, None

    def put(c):
        nonlocal column
        codes.append(c)
        if column < len(table):     # PutATTR
            attr_buf[table[column]] = colour
            column += 1

    while len(codes) < LINE_BUF and i < len(data):
        c = data[i]
        i += 1
        if c == ATTR:
            colour = data[i]
            i += 1
        elif c == SPRITE:
            n, x = data[i], data[i + 1]
            i += 2
            sprite = (SPRITE_FF if n == 0xFF else n, x)
        elif c == FONT32:
            mode, table = 32, ATTR_TABLES[32]
        elif c == FONT64:
            mode, table = 64, ATTR_TABLES[64]
        elif c == LF:
            continue
        elif c == CR:
            while len(codes) < LINE_BUF:
                put(0x20)
        else:
            put(c)
    return Line(mode, codes, attr_buf, sprite)


def screen_lines(data, extra=b''):
    """The lines of a text from top to bottom; extra is the additional text
    (file "a"), where #03 leads. #03 in the additional text is not followed."""
    attr_buf = [0] * ATTR_COLS
    starts, to_extra = line_starts(data)
    out = [screen_line(data, i, attr_buf) for i in starts]
    if to_extra and extra:
        out += [screen_line(extra, i, attr_buf) for i in line_starts(extra)[0]]
    return out


def _b64(data, width=100):
    s = base64.b64encode(data).decode('ascii')
    return '\n'.join(s[i:i + width] for i in range(0, len(s), width))


def _read(path, size=None):
    with open(path, 'rb') as f:
        data = f.read()
    if size is not None and len(data) != size:
        raise ValueError('%s: %d bytes, expected %d' % (path, len(data), size))
    return data


def _fill(template_path, values):
    with open(template_path, encoding='utf-8') as f:
        template = f.read()
    page = re.sub(r'\{\{([A-Z]+)\}\}', lambda m: values[m.group(1)], template)
    return page.encode('utf-8')


def _charmap_js():
    return json.dumps(CHARMAP).replace('<', '\\u003c')


def to_html(text, sprites=b'', font=None, title='', source='', extra=b'', home=''):
    """The page of an article: UTF-8 bytes of an HTML file.

    text, sprites, font, extra — bytes of the files (font: 6144 bytes,
    FntNabor.C; extra: the additional text); title — the title of the viewer
    (TxtDATA), its bar shows up to 20 characters; source — a line about the
    files for the ticker of the bottom line. The buttons and the bottom line
    of the viewer and the frame of its menu are taken from sources/restored
    (Buttons.C, 4bitspr1.C, menu2.C).
    home — URL of the main page of the site relative to the page (home_url),
    for the exit button; empty — the button does nothing.
    """
    font = _read(DEFAULT_FONT, FONT_SIZE) if font is None else font
    if len(font) != FONT_SIZE:
        raise ValueError('font: %d bytes, expected %d' % (len(font), FONT_SIZE))
    rows = []
    for line in screen_lines(text, extra):
        attrs = ''
        if any(a != GLOBAL for a in line.attrs):
            attrs = ' data-a="%s"' % bytes(line.attrs).hex()
        sprite = ' data-s="%d,%d"' % line.sprite if line.sprite else ''
        mode = '' if line.mode == 42 else ' class="f%d"' % line.mode
        rows.append('<div%s%s%s>%s</div>' % (mode, attrs, sprite,
                                             html.escape(line.text, quote=False)))
    ticker = TICKER % {'title': title, 'source': source}
    return _fill(TEMPLATE, {
        'TITLE': html.escape(title),
        'HOME': html.escape(home),
        'HEIGHT': str(8 * len(rows)),
        'LINES': '\n'.join(rows),
        'TICKER': html.escape(ticker),
        'FONT': _b64(font),
        'SPRITES': _b64(sprites),
        'BUTTONS': _b64(_read(BUTTONS, BUTTONS_SIZE)),
        'STATUS': _b64(_read(STATUS, STATUS_SIZE)),
        'FRAME': _b64(_read(FRAME, FRAME_SIZE)),
        'CHARMAP': _charmap_js(),
    })


def home_url(page_path):
    """URL of the main page of the site (index.html in the root of the
    repository) relative to a page; '' if they are on different drives."""
    try:
        rel = os.path.relpath(HOME_PAGE, os.path.dirname(os.path.abspath(page_path)))
    except ValueError:
        return ''
    return rel.replace(os.sep, '/')


# ------ Index of a folder ------

def index_html(title, tree, font=None, generator=None):
    """The index of a folder with articles: a menu on the left, the chosen
    article on the right. UTF-8 bytes of an HTML file.

    tree — the menu: a list of nodes ('page', label, href) and
    ('group', label, attribute, nodes); labels are drawn with the 8x8 font,
    a group label in the ink of its attribute. generator — the program named
    in the page (write_index() leaves alone an index it did not write).
    """
    font = _read(DEFAULT_FONT, FONT_SIZE) if font is None else font

    def render(nodes, depth):
        out = []
        pad = '  ' * depth
        for node in nodes:
            if node[0] == 'page':
                _, label, href = node
                out.append('%s<li><a href="%s"><span class="zx">%s</span></a></li>'
                           % (pad, html.escape(href), html.escape(label)))
            else:
                _, label, attr, children = node
                out.append('%s<li class="group"><span class="zx" data-a="%d">%s</span>\n'
                           '%s<ul>\n%s\n%s</ul></li>'
                           % (pad, attr, html.escape(label), pad,
                              render(children, depth + 1), pad))
        return '\n'.join(out)

    return _fill(INDEX_TEMPLATE, {
        'TITLE': html.escape(title),
        'GENERATOR': html.escape(generator or INDEX_GENERATOR),
        'MENU': '<ul>\n%s\n</ul>' % render(tree, 0),
        'FONT': _b64(font),
        'CHARMAP': _charmap_js(),
    })


def folder_pages(folder):
    """Pages of articles in a folder: [(file, title)] by file name. A page is
    an .html file written by to_html()."""
    out = []
    for name in sorted(os.listdir(folder), key=str.lower):
        if not name.lower().endswith(PAGE_SUFFIX) or name.lower() == INDEX_NAME:
            continue
        with open(os.path.join(folder, name), encoding='utf-8', errors='replace') as f:
            head = f.read(4096)
        if PAGE_GENERATOR not in head:
            continue
        found = re.search(r'<title>(.*?)</title>', head, re.S)
        out.append((name, html.unescape(found.group(1)) if found else name))
    return out


def write_index(folder, font=None):
    """Writes index.html of a folder with two or more pages of articles: the
    pages by file name, labels are their titles. An index written by another
    program (extract.py, by the menu of the magazine) is left as it is.
    Returns the path of the index or None."""
    path = os.path.join(folder, INDEX_NAME)
    if os.path.exists(path):
        with open(path, encoding='utf-8', errors='replace') as f:
            if 'content="%s"' % INDEX_GENERATOR not in f.read(4096):
                return None
    pages = folder_pages(folder)
    if len(pages) < 2:
        return None
    title = os.path.basename(os.path.abspath(folder))
    tree = [('group', title, INDEX_ATTR, [('page', t, name) for name, t in pages])]
    with open(path, 'wb') as f:
        f.write(index_html(title, tree, font))
    return path


def lines(data):
    """Splits a text into lines of text bytes, without control codes.

    A line ends with CR; LF is skipped wherever it stands. The text ends
    with #00 or with the end of data.
    """
    out, line, i = [], bytearray(), 0
    while i < len(data):
        c = data[i]
        if c == END:
            break
        if c in CODE_ARGS:
            i += 1 + CODE_ARGS[c]
            continue
        i += 1
        if c == LF:
            continue
        if c == CR:
            out.append(bytes(line))
            line = bytearray()
            continue
        line.append(c)
    if line:
        out.append(bytes(line))
    return out


def decode(line):
    return ''.join(GLYPHS.get(c) or bytes([c]).decode('cp866') for c in line)


def to_readable(data):
    """UTF-8 text with CRLF line ends, without control codes.

    Lines that held only a sprite stay as empty lines (room for the picture);
    empty lines at the start of the text are dropped. #FF (an empty glyph used
    as a no-break space) becomes U+00A0, as in CP866.
    """
    text = [decode(line) for line in lines(data)]
    while text and not text[0]:
        text.pop(0)
    return ''.join(line + '\r\n' for line in text).encode('utf-8')


def page_name(path):
    """Path of the page: the last extension is replaced with .html."""
    stem, ext = os.path.splitext(path)
    return (stem if ext else path) + PAGE_SUFFIX


def find_companion(path, extensions):
    """A file next to a text with the same name and one of the extensions
    (case-insensitive), or None."""
    folder = os.path.dirname(path) or '.'
    stem = os.path.splitext(os.path.basename(path))[0].lower()
    for name in sorted(os.listdir(folder)):
        s, ext = os.path.splitext(name)
        if s.lower() == stem and ext.lower() in extensions:
            return os.path.join(folder, name)
    return None


def read(path):
    with open(path, 'rb') as f:
        return f.read()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description='Text Maker text -> HTML page of the article.')
    p.add_argument('texts', nargs='+', help='text files')
    p.add_argument('--sprites', help='sprite file (one text only); default: '
                   'the file with the same name and the extension %s' % ', '.join(SPRITE_EXTENSIONS))
    p.add_argument('--extra', help='additional text (one text only); default: '
                   'the file with the same name and the extension %s' % ', '.join(EXTRA_EXTENSIONS))
    p.add_argument('--font', default=DEFAULT_FONT, help='font, 6144 bytes (FntNabor.C)')
    p.add_argument('--title', help='title (one text only); default: the file name')
    p.add_argument('-o', '--output', help='page file (one text only)')
    args = p.parse_args()
    # Wildcards: PowerShell passes them to programs as they are.
    args.texts = [path for arg in args.texts
                  for path in (sorted(glob.glob(arg)) if glob.has_magic(arg) else [arg])]
    if not args.texts:
        p.error('no text files')
    if len(args.texts) > 1 and (args.sprites or args.extra or args.title or args.output):
        p.error('--sprites, --extra, --title and -o need a single text')
    font = read(args.font)
    folders = []
    for path in args.texts:
        spr_path = args.sprites or find_companion(path, SPRITE_EXTENSIONS)
        extra_path = args.extra or find_companion(path, EXTRA_EXTENSIONS)
        files = [f for f in (path, spr_path, extra_path) if f]
        source = ' + '.join(os.path.basename(f) for f in files)
        title = args.title or os.path.splitext(os.path.basename(path))[0]
        out = args.output or page_name(path)
        page = to_html(read(path), read(spr_path) if spr_path else b'', font, title, source,
                       read(extra_path) if extra_path else b'', home_url(out))
        with open(out, 'wb') as f:
            f.write(page)
        print('%s -> %s' % (source, out))
        folder = os.path.dirname(os.path.abspath(out))
        if folder not in folders:
            folders.append(folder)
    for folder in folders:          # a folder with two or more pages gets index.html
        index = write_index(folder, font)
        if index:
            print('index: %s' % os.path.relpath(index))


if __name__ == '__main__':
    main()
