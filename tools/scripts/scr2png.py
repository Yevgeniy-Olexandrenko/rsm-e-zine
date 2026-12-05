"""ZX Spectrum screen -> PNG.

    python tools/scripts/scr2png.py [options] screen [out.png]

The input is a screen file as inSCR understands it (tools/FORMATS.md,
section 4): 6912 bytes (bitmap + attributes), 6144 (bitmap only, attributes
from --attr) or 6913 (the last byte is the border colour). --offset reads a
6912-byte screen from inside a larger file. Without out.png the picture is
written next to the input with ".png" added to its name.

The PNG is indexed (16 colours of the Spectrum palette), scaled by an
integer factor without smoothing, and carries the screen in the chunk
"zxSc", so png2scr.py converts it back exactly (tools/scripts/zxscreen.py).
extract.py writes the same pictures (scale 3) next to the screens of an image.
Example:

    python tools/scripts/scr2png.py "assets/2005-release/boot/!screen!.#" screen.png --scale 3
"""

import argparse
import sys

import zxscreen


def read_screen(data, offset, attr):
    """(6912-byte screen, border colour or None, original length) from the file data."""
    if offset is not None:
        chunk = data[offset:offset + zxscreen.SCREEN]
        if len(chunk) != zxscreen.SCREEN:
            raise zxscreen.ScreenError('no %d bytes at offset %d (file is %d bytes)'
                                       % (zxscreen.SCREEN, offset, len(data)))
        return chunk, None, zxscreen.SCREEN
    if len(data) == zxscreen.BITMAP:
        return data + bytes([attr]) * 768, None, len(data)
    if len(data) == zxscreen.SCREEN:
        return data, None, len(data)
    if len(data) == zxscreen.SCREEN_BORDER:
        return data[:zxscreen.SCREEN], data[zxscreen.SCREEN], len(data)
    raise zxscreen.ScreenError('%d bytes: expected %d, %d or %d (or use --offset)'
                               % (len(data), zxscreen.BITMAP, zxscreen.SCREEN,
                                  zxscreen.SCREEN_BORDER))


def number(text):
    """Integer in decimal, #hex or 0x hex."""
    return int(text[1:], 16) if text.startswith('#') else int(text, 0)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(
        description='ZX Spectrum screen (6912/6144/6913 bytes) -> indexed PNG '
                    'that png2scr.py converts back.',
        epilog='Numbers may be decimal, #hex or 0xhex.')
    ap.add_argument('screen', help='screen file')
    ap.add_argument('out', nargs='?', help='PNG file (default: the input name + ".png")')
    ap.add_argument('-s', '--scale', type=int, default=1,
                    help='integer scale 1..255, pixels are repeated (default 1)')
    ap.add_argument('-b', '--border', type=int, default=0,
                    help='border width in Spectrum pixels on every side, 0..255 (default 0)')
    ap.add_argument('-c', '--border-colour', type=number,
                    help='border colour 0..7 (default: the 6913th byte, otherwise 0)')
    ap.add_argument('-o', '--offset', type=number,
                    help='read a 6912-byte screen at this offset of a larger file')
    ap.add_argument('-a', '--attr', type=number, default=0x38,
                    help='attribute for a 6144-byte file without attributes (default #38)')
    ap.add_argument('-f', '--flash', choices=('normal', 'inverted'), default='normal',
                    help='FLASH phase: as stored or with ink and paper swapped (default normal)')
    ap.add_argument('-d', '--dim', type=number, default=zxscreen.DIM,
                    help='level of the non-bright colours 0..255 (default #D7; bright is #FF)')
    args = ap.parse_args()

    for name, value, lo, hi in (('scale', args.scale, 1, 255), ('border', args.border, 0, 255),
                                ('attr', args.attr, 0, 255), ('dim', args.dim, 0, 255),
                                ('border-colour', args.border_colour, 0, 7)):
        if value is not None and not lo <= value <= hi:
            ap.error('%s must be %d..%d' % (name, lo, hi))

    with open(args.screen, 'rb') as f:
        data = f.read()
    try:
        screen, border, length = read_screen(data, args.offset, args.attr)
    except zxscreen.ScreenError as err:
        sys.exit('error: %s: %s' % (args.screen, err))
    if args.border_colour is not None:
        border = args.border_colour
    png = zxscreen.to_png(screen, args.scale, args.border, border or 0,
                          args.flash == 'inverted', args.dim, length)
    out = args.out or args.screen + '.png'
    with open(out, 'wb') as f:
        f.write(png)
    side = 2 * args.border
    print('%s -> %s (%dx%d)' % (args.screen, out, (zxscreen.WIDTH + side) * args.scale,
                                (zxscreen.HEIGHT + side) * args.scale))


if __name__ == '__main__':
    main()
