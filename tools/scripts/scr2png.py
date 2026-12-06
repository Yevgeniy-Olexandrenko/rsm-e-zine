"""ZX Spectrum screen -> PNG, for viewing.

    python tools/scripts/scr2png.py screen [out.png] [--scale N]

6912 bytes (bitmap + attributes): 16 colours, FLASH is not shown.
6144 bytes (bitmap only): white on black. The picture is scaled by an
integer factor without smoothing (default 3: 768 x 576). Without out.png
it is written next to the input with ".png" added to the name.
extract.py writes such pictures next to the screens of the image.
"""

import argparse
import struct
import sys
import zlib

WIDTH, HEIGHT = 256, 192
BITMAP = 6144
SCREEN = BITMAP + 768
SIZES = (BITMAP, SCREEN)
SCALE = 3

# Index = colour + 8 * bright; colour bits: 0 blue, 1 red, 2 green.
PALETTE = [((c >> 1 & 1) * v, (c >> 2 & 1) * v, (c & 1) * v)
           for v in (0xD7, 0xFF) for c in range(8)]
WHITE_ON_BLACK = [(0, 0, 0), (0xFF, 0xFF, 0xFF)]   # paper, ink


def pixels(data):
    """Rows of palette indices, 256 x 192, and the palette."""
    rows = []
    for y in range(HEIGHT):
        base = ((y & 0xC0) << 5) | ((y & 0x07) << 8) | ((y & 0x38) << 2)
        row = []
        for xb in range(32):
            byte = data[base + xb]
            if len(data) == BITMAP:
                ink, paper = 1, 0
            else:
                a = data[BITMAP + (y >> 3) * 32 + xb]
                bright = 8 * (a >> 6 & 1)
                ink, paper = (a & 7) + bright, (a >> 3 & 7) + bright
            for bit in range(7, -1, -1):
                row.append(ink if byte >> bit & 1 else paper)
        rows.append(row)
    return rows, WHITE_ON_BLACK if len(data) == BITMAP else PALETTE


def to_png(data, scale=SCALE):
    """Indexed PNG of a 6912- or 6144-byte screen, each pixel scale x scale."""
    if len(data) not in SIZES:
        raise ValueError('%d bytes: a screen is %d or %d bytes' % (len(data), SCREEN, BITMAP))
    rows, pal = pixels(data)
    raw = bytearray()
    for row in rows:
        raw += (b'\0' + bytes(c for c in row for _ in range(scale))) * scale

    def chunk(tag, body):
        return (struct.pack('>I', len(body)) + tag + body
                + struct.pack('>I', zlib.crc32(tag + body)))

    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', WIDTH * scale, HEIGHT * scale, 8, 3, 0, 0, 0))
            + chunk(b'PLTE', b''.join(bytes(c) for c in pal))
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='ZX Spectrum screen (6912 or 6144 bytes) -> PNG.')
    ap.add_argument('screen', help='screen file')
    ap.add_argument('out', nargs='?', help='PNG file (default: the input name + ".png")')
    ap.add_argument('-s', '--scale', type=int, default=SCALE,
                    help='integer scale 1..16 (default %d)' % SCALE)
    args = ap.parse_args()
    if not 1 <= args.scale <= 16:
        ap.error('scale must be 1..16')
    with open(args.screen, 'rb') as f:
        data = f.read()
    try:
        png = to_png(data, args.scale)
    except ValueError as err:
        sys.exit('error: %s: %s' % (args.screen, err))
    out = args.out or args.screen + '.png'
    with open(out, 'wb') as f:
        f.write(png)
    print('%s -> %s' % (args.screen, out))


if __name__ == '__main__':
    main()
