"""PNG -> ZX Spectrum screen.

    python tools/scripts/png2scr.py [options] picture.png [out]

Converts a picture made by scr2png.py or extract.py (name.png next to a
screen) back to the screen, also after editing. Cells (8x8) that still show
what the chunk "zxSc" stores are taken from it byte for byte; changed cells,
and any PNG without the chunk, are made from the pixels: the 16 colours of
the Spectrum palette, at most two colours and one BRIGHT per cell, an
integer scale without smoothing. Rules: tools/FORMATS.md, section 4.

Without out the screen is written next to the PNG, with ".png" removed from
the name; an existing file with other content is replaced only with --force.
"""

import argparse
import os
import sys

import zxscreen


def number(text):
    """Integer in decimal, #hex or 0x hex."""
    return int(text[1:], 16) if text.startswith('#') else int(text, 0)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(
        description='PNG (from scr2png.py / extract.py, edited or new) -> ZX Spectrum screen.',
        epilog='Numbers may be decimal, #hex or 0xhex.')
    ap.add_argument('picture', help='PNG file')
    ap.add_argument('out', nargs='?',
                    help='screen file (default: the PNG name without ".png")')
    ap.add_argument('--size', type=int, choices=(6144, 6912, 6913),
                    help='output size: bitmap only, screen, screen + border byte '
                         '(default: as the original in the chunk, otherwise 6912)')
    ap.add_argument('-b', '--border', type=int,
                    help='border width in Spectrum pixels, for a PNG without the chunk (default 0)')
    ap.add_argument('-d', '--dim', type=number,
                    help='level of the non-bright colours, for a PNG without the chunk '
                         '(default #D7)')
    ap.add_argument('-n', '--nearest', action='store_true',
                    help='take the nearest palette colour instead of requiring exact colours')
    ap.add_argument('--no-meta', action='store_true',
                    help='ignore the chunk zxSc: convert from the pixels only')
    ap.add_argument('-f', '--force', action='store_true',
                    help='replace an existing output file with other content')
    args = ap.parse_args()

    if args.out:
        out = args.out
    elif args.picture.lower().endswith('.png') and len(args.picture) > 4:
        out = args.picture[:-4]
    else:
        ap.error('give the output file name')

    with open(args.picture, 'rb') as f:
        data = f.read()
    try:
        screen, info = zxscreen.from_png(data, args.dim, args.border, args.nearest,
                                         use_meta=not args.no_meta)
    except (zxscreen.ScreenError, ValueError) as err:
        sys.exit('error: %s: %s' % (args.picture, err))

    size = args.size or info['length']
    if size == zxscreen.BITMAP:
        result = screen[:zxscreen.BITMAP]
    elif size == zxscreen.SCREEN_BORDER:
        result = screen + bytes([info['border_colour']])
    else:
        result = screen

    if os.path.exists(out) and not args.force:
        with open(out, 'rb') as f:
            if f.read() != result:
                sys.exit('error: %s exists and differs; use --force to replace it' % out)
    with open(out, 'wb') as f:
        f.write(result)
    how = ('cells: %d from the chunk, %d from the pixels' % (info['kept'], info['converted'])
           if info['meta'] else 'no chunk zxSc: made from the pixels')
    print('%s -> %s (%d bytes; %s)' % (args.picture, out, len(result), how))


if __name__ == '__main__':
    main()
