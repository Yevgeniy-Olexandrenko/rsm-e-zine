"""PNG picture -> ZX Spectrum binary block for INCBIN.

    python tools/scripts/gfx.py picture.C.png [out]

Without out the result is written next to the picture without ".png"
(Buttons.C.png -> Buttons.C). build.py does the same for every *.png
of a source folder before the assembler runs.

One layout for every picture:

- The picture is a grid of 8x8 cells. A cell is a separator (all
  #404040) or data. Width and height are multiples of 8.
- A sprite is a rectangle of data cells surrounded by separators.
  Its points: white = ink (1), black = paper (0).
- Attributes are optional: a grid of 8x8 cells right under the points,
  the same size, one cell per character position. A cell has a frame
  of #808080, a 2x2 square of INK in the centre, PAPER around it.
- Sprites go to the file in reading order: by top edge, then by left
  edge. A sprite gives its points row by row, top to bottom, one byte
  per 8 points, then its attributes row by row.

Colours are quantized per channel, so a picture may drift a little from
the exact values:

    #00-#2F  0           #60-#9F  attribute frame
    #30-#5F  separator   #A0-#EA  1, normal (#BB)   #EB-#FF  1, bright

Any point that does not fit the layout is an error with its coordinates.
FLASH is not expressed; with INK and PAPER both black BRIGHT is 0.
"""

import struct
import sys
import zlib

SEP, FRAME = 'separator', 'frame'


class GfxError(Exception):
    pass


# --- PNG reader (no interlace) -------------------------------------------

def read_png(data):
    """-> (width, height, rows of (r, g, b) tuples)."""
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise GfxError('not a PNG file')
    pos, idat, palette, trns, width = 8, bytearray(), None, None, None
    while pos < len(data):
        length, tag = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b'IHDR':
            width, height, depth, ctype, _, _, interlace = struct.unpack('>IIBBBBB', body)
        elif tag == b'PLTE':
            palette = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif tag == b'tRNS':
            trns = body
        elif tag == b'IDAT':
            idat += body
        elif tag == b'IEND':
            break
    if width is None:
        raise GfxError('PNG has no IHDR chunk')
    if interlace:
        raise GfxError('interlaced PNG is not supported')
    if (ctype, depth) not in {(0, 1), (0, 2), (0, 4), (0, 8), (0, 16), (2, 8), (2, 16),
                              (3, 1), (3, 2), (3, 4), (3, 8), (4, 8), (4, 16), (6, 8), (6, 16)}:
        raise GfxError('PNG colour type %d with %d bits is not supported' % (ctype, depth))
    if ctype == 3 and not palette:
        raise GfxError('PNG with a palette has no PLTE chunk')
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    bpp = max(1, channels * depth // 8)          # bytes per pixel, for filters
    stride = (width * channels * depth + 7) // 8
    raw = zlib.decompress(bytes(idat))
    rows, prev = [], bytearray(stride)
    for y in range(height):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1:
                line[i] = (line[i] + a) & 0xFF
            elif f == 2:
                line[i] = (line[i] + b) & 0xFF
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 0xFF
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 0xFF
            elif f != 0:
                raise GfxError('bad PNG filter %d' % f)
        prev = line
        # samples of the line
        if depth == 8:
            s = list(line)
        elif depth == 16:
            s = list(line[0::2])
        else:
            s = [(line[i * depth // 8] >> (8 - depth - (i * depth) % 8)) & ((1 << depth) - 1)
                 for i in range(width * channels)]
        row = []
        for x in range(width):
            px = s[x * channels:(x + 1) * channels]
            if ctype == 3:
                if trns is not None and px[0] < len(trns) and trns[px[0]] < 128:
                    raise GfxError('transparent point at %d,%d' % (x, y))
                row.append(palette[px[0]])
                continue
            if depth < 8:                         # grey 1/2/4 bits -> 0..255
                px = [v * 255 // ((1 << depth) - 1) for v in px]
            if ctype in (4, 6) and px[-1] < 128:
                raise GfxError('transparent point at %d,%d' % (x, y))
            row.append(tuple(px[:3]) if ctype in (2, 6) else (px[0],) * 3)
        rows.append(row)
    return width, height, rows


# --- colours ---------------------------------------------------------------

def band(v):
    if v < 0x30: return 0
    if v < 0x60: return SEP
    if v < 0xA0: return FRAME
    return 1 if v < 0xEB else 2               # 2 = bright


def classify(rgb, x, y):
    """-> SEP, FRAME or (colour 0..7, bright 0/1/None)."""
    b = [band(v) for v in rgb]
    for marker in (SEP, FRAME):
        if marker in b:
            if b.count(marker) != 3:
                raise GfxError('point %d,%d: colour #%02X%02X%02X is neither a marker nor a ZX colour'
                               % ((x, y) + tuple(rgb)))
            return marker
    lit = [v for v in b if v]
    if 1 in lit and 2 in lit:
        raise GfxError('point %d,%d: colour #%02X%02X%02X mixes normal and bright'
                       % ((x, y) + tuple(rgb)))
    r, g, bl = (1 if v else 0 for v in b)
    return (g << 2 | r << 1 | bl, (1 if 2 in lit else 0) if lit else None)


# --- layout ----------------------------------------------------------------

def to_bin(png):
    """PNG data -> bytes of the binary block."""
    w, h, rows = read_png(png)
    if w % 8 or h % 8:
        raise GfxError('size %dx%d is not a multiple of 8' % (w, h))
    cw, ch = w // 8, h // 8
    px = [[classify(rows[y][x], x, y) for x in range(w)] for y in range(h)]

    def cell(cx, cy):
        return [px[cy * 8 + j][cx * 8 + i] for j in range(8) for i in range(8)]

    data = [[None] * cw for _ in range(ch)]
    for cy in range(ch):
        for cx in range(cw):
            c = cell(cx, cy)
            n = c.count(SEP)
            if n and n != 64:
                raise GfxError('cell %d,%d (point %d,%d): separator mixed with data'
                               % (cx, cy, cx * 8, cy * 8))
            data[cy][cx] = n == 0

    # rectangles of data cells, in reading order
    seen = [[False] * cw for _ in range(ch)]
    sprites = []
    for cy in range(ch):
        for cx in range(cw):
            if not data[cy][cx] or seen[cy][cx]:
                continue
            stack, comp = [(cx, cy)], []
            seen[cy][cx] = True
            while stack:
                x, y = stack.pop()
                comp.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < cw and 0 <= ny < ch and data[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            x0 = min(x for x, _ in comp); x1 = max(x for x, _ in comp)
            y0 = min(y for _, y in comp); y1 = max(y for _, y in comp)
            if len(comp) != (x1 - x0 + 1) * (y1 - y0 + 1):
                raise GfxError('sprite at point %d,%d is not a rectangle' % (x0 * 8, y0 * 8))
            sprites.append((y0, x0, x1 - x0 + 1, y1 - y0 + 1))
    if not sprites:
        raise GfxError('no sprites in the picture')
    sprites.sort()

    out = bytearray()
    for y0, x0, sw, sh in sprites:
        where = 'sprite at point %d,%d' % (x0 * 8, y0 * 8)
        # a row of attribute cells has a frame in every cell
        kinds = []
        for r in range(sh):
            frames = [FRAME in cell(x0 + i, y0 + r) for i in range(sw)]
            if any(frames) and not all(frames):
                raise GfxError('%s: row %d of cells mixes points and attributes' % (where, r))
            kinds.append(all(frames))
        npix = kinds.index(True) if True in kinds else sh
        if not all(kinds[npix:]):
            raise GfxError('%s: attribute cells must follow the points' % where)
        if npix < sh and sh - npix != npix:
            raise GfxError('%s: %d rows of points, %d rows of attributes' % (where, npix, sh - npix))
        # points
        for y in range(y0 * 8, (y0 + npix) * 8):
            for xb in range(x0, x0 + sw):
                byte = 0
                for i in range(8):
                    v = px[y][xb * 8 + i]
                    if v not in ((7, 0), (7, 1), (0, None)):
                        raise GfxError('point %d,%d: points must be white or black' % (xb * 8 + i, y))
                    byte = byte << 1 | (v[0] == 7)
                out.append(byte)
        # attributes
        for r in range(npix, sh):
            for i in range(sw):
                cx, cy = x0 + i, y0 + r
                ink, paper = set(), set()
                for j in range(8):
                    for k in range(8):
                        v = px[cy * 8 + j][cx * 8 + k]
                        ring = j in (0, 7) or k in (0, 7)
                        if ring != (v == FRAME):
                            raise GfxError('point %d,%d: the frame of an attribute cell is 1 point'
                                           % (cx * 8 + k, cy * 8 + j))
                        if not ring:
                            (ink if j in (3, 4) and k in (3, 4) else paper).add(v)
                if len(ink) != 1 or len(paper) != 1:
                    raise GfxError('attribute cell at point %d,%d: INK and PAPER must be one colour each'
                                   % (cx * 8, cy * 8))
                (ic, ib), (pc, pb) = ink.pop(), paper.pop()
                if None not in (ib, pb) and ib != pb:
                    raise GfxError('attribute cell at point %d,%d: INK and PAPER differ in BRIGHT'
                                   % (cx * 8, cy * 8))
                bright = ib if ib is not None else pb or 0
                out.append(bright << 6 | pc << 3 | ic)
    return bytes(out)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) == 3 else (src[:-4] if src.lower().endswith('.png') else src + '.bin')
    try:
        with open(src, 'rb') as f:
            data = to_bin(f.read())
    except GfxError as e:
        sys.exit('%s: %s' % (src, e))
    with open(dst, 'wb') as f:
        f.write(data)
    print('%s -> %s (%d bytes)' % (src, dst, len(data)))


if __name__ == '__main__':
    main()
