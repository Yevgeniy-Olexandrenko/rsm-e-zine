"""ZX Spectrum screens and PNG, in both directions.

to_png() renders a screen into an indexed PNG (16 colours of the Spectrum
palette, integer scale without smoothing) and puts the screen itself into
the private chunk "zxSc". from_png() converts a PNG back:

  * cells (8x8) whose pixels still show what the stored screen shows are
    taken from the chunk byte for byte, with FLASH and the colours that do
    not show;
  * changed cells, and the whole picture if there is no chunk, are made
    from the pixels: at most two colours per cell, one BRIGHT for both;
    which colour is ink follows the stored cell where possible.

Format and rules: tools/FORMATS.md, section 4 (screens).
"""

import struct
import zlib

WIDTH, HEIGHT = 256, 192
BITMAP = 6144
SCREEN = BITMAP + 768
SCREEN_BORDER = SCREEN + 1
DIM = 0xD7                 # level of the non-bright colours; bright is #FF
CHUNK = b'zxSc'            # ancillary, private, safe to copy
CHUNK_VERSION = 1
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'


class ScreenError(Exception):
    pass


# ------ screen ------

def palette(dim=DIM):
    """16 colours: index = colour + 8 * bright; colour bits: 0 blue, 1 red, 2 green."""
    pal = []
    for level in (dim, 0xFF):
        for c in range(8):
            pal.append(((c >> 1 & 1) * level, (c >> 2 & 1) * level, (c & 1) * level))
    return pal


def line_offset(y):
    """Offset of pixel line y in the bitmap."""
    return ((y & 0xC0) << 5) | ((y & 0x07) << 8) | ((y & 0x38) << 2)


def render(screen, flash_inverted=False):
    """Rows of palette indices, 256 x 192, from 6912 bytes."""
    rows = []
    for y in range(HEIGHT):
        base = line_offset(y)
        row = []
        for xb in range(32):
            byte = screen[base + xb]
            a = screen[BITMAP + (y >> 3) * 32 + xb]
            ink, paper, bright = a & 7, a >> 3 & 7, a >> 6 & 1
            if flash_inverted and a & 0x80:
                ink, paper = paper, ink
            for bit in range(7, -1, -1):
                row.append((ink if byte >> bit & 1 else paper) + 8 * bright)
        rows.append(row)
    return rows


def add_border(rows, size, colour):
    """Surrounds the picture with a border of `size` pixels on every side."""
    if not size:
        return rows
    width = len(rows[0]) + 2 * size
    edge = [[colour] * width for _ in range(size)]
    return edge + [[colour] * size + row + [colour] * size for row in rows] + edge


# ------ PNG ------

def _chunk(tag, body):
    return struct.pack('>I', len(body)) + tag + body + struct.pack('>I', zlib.crc32(tag + body))


def write_png(rows, pal, scale=1, extra=()):
    """Indexed PNG, each pixel repeated scale x scale; extra: (tag, body) chunks."""
    w, h = len(rows[0]) * scale, len(rows) * scale
    raw = bytearray()
    for row in rows:
        raw += (b'\0' + bytes(c for c in row for _ in range(scale))) * scale   # filter 0
    return (PNG_SIGNATURE
            + _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0))
            + _chunk(b'PLTE', b''.join(bytes(c) for c in pal))
            + b''.join(_chunk(tag, body) for tag, body in extra)
            + _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + _chunk(b'IEND', b''))


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def read_png(data):
    """(width, height, rows of RGB tuples, {chunk tag: body}) of a non-interlaced PNG.

    Colour types 0, 2, 3, 4, 6, bit depths 1..16; alpha is ignored.
    """
    if data[:8] != PNG_SIGNATURE:
        raise ScreenError('not a PNG file')
    pos, chunks, idat = 8, {}, bytearray()
    while pos + 8 <= len(data):
        length, tag = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        crc = data[pos + 8 + length:pos + 12 + length]
        if len(body) != length or len(crc) != 4:
            raise ScreenError('PNG is truncated')
        if struct.unpack('>I', crc)[0] != zlib.crc32(tag + body):
            raise ScreenError('PNG chunk %s: bad CRC' % tag.decode('latin-1'))
        if tag == b'IDAT':
            idat += body
        else:
            chunks.setdefault(tag, body)
        pos += 12 + length
        if tag == b'IEND':
            break
    if b'IHDR' not in chunks:
        raise ScreenError('PNG without IHDR')
    w, h, depth, ctype, _, _, interlace = struct.unpack('>IIBBBBB', chunks[b'IHDR'])
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype)
    if channels is None or depth not in (1, 2, 4, 8, 16):
        raise ScreenError('PNG colour type %d, depth %d: not supported' % (ctype, depth))
    if interlace:
        raise ScreenError('interlaced PNG is not supported: save it without interlacing')
    if ctype == 3 and b'PLTE' not in chunks:
        raise ScreenError('indexed PNG without a palette')
    raw = zlib.decompress(bytes(idat))
    bpp = max(1, channels * depth // 8)
    stride = (w * channels * depth + 7) // 8
    if len(raw) < h * (stride + 1):
        raise ScreenError('PNG image data is truncated')
    pal = chunks.get(b'PLTE', b'')
    maxv = (1 << depth) - 1
    rows, prev = [], bytearray(stride)
    for y in range(h):
        ftype = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ftype == 1:
                line[i] = (line[i] + a) & 0xFF
            elif ftype == 2:
                line[i] = (line[i] + b) & 0xFF
            elif ftype == 3:
                line[i] = (line[i] + ((a + b) >> 1)) & 0xFF
            elif ftype == 4:
                line[i] = (line[i] + _paeth(a, b, c)) & 0xFF
            elif ftype != 0:
                raise ScreenError('PNG filter type %d' % ftype)
        prev = line
        if depth == 8:
            samples = line
        elif depth == 16:
            samples = line[0::2]            # high bytes
        else:
            per = 8 // depth
            samples = [(line[i // per] >> (8 - depth * (i % per + 1))) & maxv
                       for i in range(w * channels)]
        row = []
        for x in range(w):
            s = samples[x * channels:(x + 1) * channels]
            if ctype == 3:
                if 3 * s[0] + 3 > len(pal):
                    raise ScreenError('PNG pixel uses a colour outside the palette')
                row.append(tuple(pal[3 * s[0]:3 * s[0] + 3]))
            elif ctype in (0, 4):
                g = s[0] * 255 // maxv if depth < 8 else s[0]
                row.append((g, g, g))
            else:
                row.append(tuple(s[:3]))
        rows.append(row)
    return w, h, rows, chunks


# ------ screen <-> PNG ------

def to_png(screen, scale=1, border=0, border_colour=0, flash_inverted=False, dim=DIM,
           length=SCREEN):
    """PNG of a 6912-byte screen with the screen in the chunk zxSc.

    length: size of the original file (6144, 6912 or 6913), for from_png.
    border_colour: the 6913th byte as it is (bits 0-2 are the colour).
    """
    if len(screen) != SCREEN:
        raise ScreenError('screen must be %d bytes' % SCREEN)
    rows = add_border(render(screen, flash_inverted), border, border_colour & 7)
    meta = struct.pack('<BBBBBBH', CHUNK_VERSION, scale, border, border_colour, dim,
                       1 if flash_inverted else 0, length) + bytes(screen)
    return write_png(rows, palette(dim), scale, [(CHUNK, zlib.compress(meta, 9))])


def read_meta(chunks):
    """Parameters and screen from the chunk zxSc, or None."""
    body = chunks.get(CHUNK)
    if body is None:
        return None
    try:
        meta = zlib.decompress(body)
    except zlib.error:
        raise ScreenError('chunk zxSc is damaged')
    if len(meta) != 8 + SCREEN or meta[0] != CHUNK_VERSION:
        raise ScreenError('chunk zxSc: unknown version or size')
    _, scale, border, border_colour, dim, flags, length = struct.unpack('<BBBBBBH', meta[:8])
    return {'scale': scale, 'border': border, 'border_colour': border_colour, 'dim': dim,
            'flash_inverted': bool(flags & 1), 'length': length, 'screen': meta[8:]}


def _key(index):
    """Palette index -> (colour, bright); black has no visible BRIGHT."""
    colour = index & 7
    return (colour, None if colour == 0 else index >> 3)


def from_png(data, dim=None, border=None, nearest=False, use_meta=True):
    """Converts a PNG back to a screen.

    Returns (screen 6912 bytes, info): info has 'length' (size of the
    original file), 'border_colour', 'meta' (chunk used), 'kept' and
    'converted' (cells taken from the chunk / made from the pixels).
    dim, border: for a PNG without the chunk (defaults: #D7, 0).
    nearest: map colours to the nearest palette colour instead of exact match.
    """
    w, h, rgb, chunks = read_png(data)
    meta = read_meta(chunks) if use_meta else None
    if meta:
        dim, border = meta['dim'], meta['border']
    dim = DIM if dim is None else dim
    border = border or 0
    full_w, full_h = WIDTH + 2 * border, HEIGHT + 2 * border
    if w % full_w or h % full_h or w // full_w != h // full_h or not w:
        raise ScreenError('picture %dx%d is not %dx%d times an integer scale'
                          % (w, h, full_w, full_h))
    k = w // full_w

    pal = palette(dim)
    exact = {}
    for i, c in enumerate(pal):
        exact.setdefault(c, _key(i))
    unique = list(exact.items())

    def colour_of(c, x, y):
        key = exact.get(c)
        if key is not None:
            return key
        if not nearest:
            raise ScreenError('PNG pixel %d,%d: colour #%02X%02X%02X is not in the Spectrum '
                              'palette (dim #%02X)' % (x, y, c[0], c[1], c[2], dim))
        return min(unique, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[0], c)))[1]

    # one Spectrum pixel = one k x k block of equal pixels
    keys = []
    for y in range(HEIGHT):
        py = (y + border) * k
        row = []
        for x in range(WIDTH):
            px = (x + border) * k
            c = rgb[py][px]
            for dy in range(k):
                line = rgb[py + dy]
                for dx in range(k):
                    if line[px + dx] != c:
                        raise ScreenError('Spectrum pixel %d,%d: the %dx%d block is not of one colour '
                                          '(picture smoothed or resized?)' % (x, y, k, k))
            row.append(colour_of(c, px, py))
        keys.append(row)
    border_colour = None
    if meta:
        border_colour = meta['border_colour']          # the 6913th byte as stored
    if border:
        shown_border = colour_of(rgb[0][0], 0, 0)[0]
        if border_colour is None or shown_border != border_colour & 7:
            border_colour = shown_border

    stored = meta['screen'] if meta else None
    inverted = bool(meta and meta['flash_inverted'])
    shown = render(stored, inverted) if stored else None
    screen = bytearray(SCREEN)
    kept = converted = 0
    errors = []
    for cy in range(24):
        for cx in range(32):
            cell = [keys[cy * 8 + dy][cx * 8 + dx] for dy in range(8) for dx in range(8)]
            hint = stored[BITMAP + cy * 32 + cx] if stored else None
            if stored and cell == [_key(shown[cy * 8 + dy][cx * 8 + dx])
                                   for dy in range(8) for dx in range(8)]:
                screen[BITMAP + cy * 32 + cx] = hint
                for dy in range(8):
                    off = line_offset(cy * 8 + dy) + cx
                    screen[off] = stored[off]
                kept += 1
                continue
            try:
                attr, bits = _convert_cell(cell, hint, inverted)
            except ScreenError as err:
                errors.append('cell %d,%d (pixels %d,%d): %s' % (cx, cy, cx * 8, cy * 8, err))
                continue
            screen[BITMAP + cy * 32 + cx] = attr
            for dy in range(8):
                screen[line_offset(cy * 8 + dy) + cx] = bits[dy]
            converted += 1
    if errors:
        more = '' if len(errors) <= 10 else '\n... %d more' % (len(errors) - 10)
        raise ScreenError('%d cells cannot be a Spectrum screen:\n%s%s'
                          % (len(errors), '\n'.join(errors[:10]), more))
    info = {'length': meta['length'] if meta else SCREEN,
            'border_colour': border_colour or 0,
            'meta': meta is not None, 'kept': kept, 'converted': converted}
    return bytes(screen), info


def _convert_cell(cell, hint, inverted):
    """(attribute, 8 bitmap bytes) of an 8x8 cell from its (colour, bright) pixels.

    hint: the stored attribute of the cell or None. Rules (FORMATS.md, section 4):
    ink and paper keep their roles from the hint where the colours allow;
    otherwise the more frequent colour is paper. FLASH comes from the hint.
    """
    colours = sorted({c for c, _ in cell})
    brights = {b for _, b in cell if b is not None}
    if len(colours) > 2:
        raise ScreenError('%d colours, at most 2 allowed' % len(colours))
    if len(brights) > 1:
        raise ScreenError('BRIGHT and normal colours together')
    flash = hint >> 7 & 1 if hint is not None else 0
    if brights:
        bright = brights.pop()
    else:
        bright = hint >> 6 & 1 if hint is not None else 0
    # the roles as they are shown: with inverted FLASH the shown ink is the paper
    h_ink = h_paper = None
    if hint is not None:
        h_ink, h_paper = hint & 7, hint >> 3 & 7
        if inverted and flash:
            h_ink, h_paper = h_paper, h_ink
    if len(colours) == 2:
        a, b = colours
        if h_paper in colours and h_ink in colours and h_ink != h_paper:
            ink, paper = h_ink, h_paper
        elif h_paper in colours:
            paper = h_paper
            ink = b if paper == a else a
        elif h_ink in colours:
            ink = h_ink
            paper = b if ink == a else a
        else:
            count_a = sum(1 for c, _ in cell if c == a)
            paper, ink = (a, b) if count_a >= 64 - count_a else (b, a)
    else:
        c = colours[0]
        if c == h_paper:
            paper, ink = c, h_ink
        elif c == h_ink:
            paper, ink = h_paper, c
        else:
            paper = c
            ink = h_ink if h_ink is not None else (0 if c else 7)
    bits = []
    for dy in range(8):
        byte = 0
        for dx in range(8):
            byte = byte << 1 | (1 if cell[dy * 8 + dx][0] == ink and ink != paper else 0)
        bits.append(byte)
    if inverted and flash:
        ink, paper = paper, ink
    return flash << 7 | bright << 6 | paper << 3 | ink, bits
