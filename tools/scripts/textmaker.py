"""Text Maker texts (articles of the magazine), see tools/FORMATS.md, section 4.1.

to_readable() makes a cleaned copy for reading on PC: control codes are
removed, CP866 is converted to UTF-8. It is one-way: the original cannot be
restored from it.

    python tools/scripts/textmaker.py file...

writes next to each file its readable copy: name.utf8.txt (the last
extension is replaced). extract.py does the same for the texts of an image.
"""

import os
import sys

READABLE_SUFFIX = '.utf8.txt'

# Control codes and the number of argument bytes after them.
CODE_ARGS = {
    0x01: 0,    # line in the 8x8 font, 32 columns
    0x02: 0,    # line in the 4x8 font, 64 columns
    0x03: 0,    # switch to the additional text (RSM extension)
    0x10: 1,    # #10 n: attribute
    0x18: 2,    # #18 n x: sprite
}
CR, LF, END = 0x0D, 0x0A, 0x00

# Glyphs of the magazine font that differ from CP866.
GLYPHS = {0x7F: '©'}   # (c)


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


def readable_name(path):
    """Path of the readable copy: the last extension is replaced with .utf8.txt."""
    stem, ext = os.path.splitext(path)
    return (stem if ext else path) + READABLE_SUFFIX


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for path in sys.argv[1:]:
        with open(path, 'rb') as f:
            data = f.read()
        out = readable_name(path)
        with open(out, 'wb') as f:
            f.write(to_readable(data))
        print('%s -> %s' % (path, out))


if __name__ == '__main__':
    main()
