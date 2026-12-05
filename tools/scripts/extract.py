"""Extracts all files from a TRD image (including HRIP archive contents)
into the assets folder and writes the manifest.

    python tools/scripts/extract.py [image.trd] [assets_folder]

Default: release/2005-release/3BIT_01.TRD -> assets/2005-release/.

Layout (see tools/FORMATS.md, section 6):
  * each BASIC file (type B) opens a folder named after it;
  * the files after it, up to the next BASIC, go to the same folder;
  * an HRIP archive belongs to no BASIC file: it is unpacked into a
    top-level folder named after it (name.hrp), as a directory of its files;
  * files of some archives are sorted into subfolders by extension
    (ARCHIVE_SUBFOLDERS);
  * next to each text (.txt) a cleaned copy for reading on PC is written
    (name.utf8.txt, see textmaker.py); the manifest names it in "readable";
  * next to each file that looks like a screen (6912 or 6913 bytes) its
    picture is written: name + ".png", scaled by PICTURE_SCALE, with the
    screen inside, so png2scr.py converts it back (zxscreen.py); the
    manifest names it in "picture".

Files listed in the old manifest are deleted first. Build rules
([file.build], [file.member.build]) of the old manifest are kept, and
files with such rules are not written to the assets.
"""

import hashlib
import os
import sys
import tomllib

import hrip
import textmaker
import trdos
import zxscreen

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_IMAGE = os.path.join(ROOT, 'release', '2005-release', '3BIT_01.TRD')
DEFAULT_OUT = os.path.join(ROOT, 'assets', '2005-release')
MANIFEST = 'manifest.toml'

# Archive name (TR-DOS) -> {extension: subfolder}, extension case-insensitive.
# Files with other extensions stay in the archive folder itself.
_MAGAZINE_DATA = {
    'm': 'music',
    'scr': 'screen',
    'txt': 'text',
    'spr': 'text',
    'c': 'code',
}
READABLE_EXT = 'txt'            # texts that get a readable copy
READABLE_SUFFIX = textmaker.READABLE_SUFFIX
PICTURE_SIZES = (zxscreen.SCREEN, zxscreen.SCREEN_BORDER)   # 6144 is not taken: FntNabor.C
PICTURE_SUFFIX = '.png'
PICTURE_SCALE = 3               # 768 x 576

ARCHIVE_SUBFOLDERS = {
    '3bitdata': _MAGAZINE_DATA,     # 3BIT_01.TRD
    'test': _MAGAZINE_DATA,         # demo version, 3BIT_DEMO.TRD
}


def display_path(path):
    """Path relative to the repository, or absolute if it is elsewhere."""
    path = os.path.abspath(path)
    try:
        rel = os.path.relpath(path, ROOT)
    except ValueError:              # another drive
        rel = '..'
    return (path if rel.startswith('..') else rel).replace('\\', '/')


def md5(data):
    return hashlib.md5(data).hexdigest()


def toml_str(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == '\\':
            out.append('\\\\')
        elif o < 0x20 or o == 0x7F:
            out.append('\\u%04X' % o)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)


def hexw(v):
    return '0x%04X' % v


class Paths:
    """Keeps paths unique (case-insensitive, as in Windows)."""

    def __init__(self):
        self.used = set()
        self.paths = []

    def take(self, folder, name):
        stem, dot, ext = name.rpartition('.')
        candidate, n = name, 1
        join = lambda c: (folder + '/' + c) if folder else c
        while join(candidate).lower() in self.used:
            candidate = '%s[%d]%s%s' % (stem, n, dot, ext)
            n += 1
        path = join(candidate)
        self.used.add(path.lower())
        self.paths.append(path)
        return path

    def all(self):
        return self.paths


def write_file(out_dir, rel, data):
    full = os.path.join(out_dir, *rel.split('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'wb') as f:
        f.write(data)


def write_readable(out_dir, paths, rel, content, w):
    """Writes the readable copy of a text next to it, adds "readable" to the manifest."""
    folder, _, name = rel.rpartition('/')
    stem, dot, ext = name.rpartition('.')
    if not dot or ext.lower() != READABLE_EXT:
        return 0
    readable = paths.take(folder, stem + READABLE_SUFFIX)
    write_file(out_dir, readable, textmaker.to_readable(content))
    w('readable = %s  # cleaned copy for reading, not used by the build' % toml_str(readable))
    return 1


def write_picture(out_dir, paths, rel, content, w):
    """Writes the PNG of a screen next to it, adds "picture" to the manifest."""
    if len(content) not in PICTURE_SIZES:
        return 0
    folder, _, name = rel.rpartition('/')
    picture = paths.take(folder, name + PICTURE_SUFFIX)
    border = content[zxscreen.SCREEN] if len(content) == zxscreen.SCREEN_BORDER else 0
    write_file(out_dir, picture, zxscreen.to_png(content[:zxscreen.SCREEN], PICTURE_SCALE,
                                                 border_colour=border, length=len(content)))
    w('picture = %s  # PNG of the screen (png2scr.py converts it back), not used by the build'
      % toml_str(picture))
    return 1


def write_rule(w, table, rule):
    w('')
    w('[%s]' % table)
    for key, value in rule.items():
        w('%s = %s' % (key, toml_str(value)))


def clean_previous(out_dir):
    """Deletes the files of the old manifest and emptied folders.

    Returns the build rules of the old manifest: {path: build}.
    """
    rules = {}
    out_dir = os.path.abspath(out_dir)   # the folder walk-up below compares absolute paths
    path = os.path.join(out_dir, MANIFEST)
    if not os.path.exists(path):
        return rules
    with open(path, 'rb') as f:
        old = tomllib.load(f)
    dirs = set()
    for entry in old.get('file', []):
        for item in [entry] + entry.get('member', []):
            if item.get('archive'):
                continue
            if 'build' in item:
                rules[item['path']] = item['build']
            for rel in (item['path'], item.get('readable'), item.get('picture')):
                if not rel:
                    continue
                full = os.path.join(out_dir, *rel.split('/'))
                if os.path.isfile(full):
                    os.remove(full)
                d = os.path.dirname(full)
                while os.path.normcase(d) != os.path.normcase(os.path.abspath(out_dir)):
                    dirs.add(d)
                    d = os.path.dirname(d)
    for d in sorted(dirs, key=len, reverse=True):
        if os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
    return rules


def extract(image_path, out_dir):
    """Returns (files written, readable copies, pictures, build rules kept)."""
    rules = clean_previous(out_dir)
    img = trdos.Image.load(image_path)
    paths = Paths()
    lines = []
    w = lines.append

    w('# Manifest of the disk image %s.' % os.path.basename(image_path))
    w('# Generated by tools/scripts/extract.py from %s.' % display_path(image_path))
    w('# Source of truth for the build: order, TR-DOS names and attributes, checksums.')
    w('# START/LENGTH are as in the TR-DOS catalog; path is relative to this folder.')
    w('')
    w('[disk]')
    w('label = %s' % toml_str(img.label))
    w('disk_type = 0x%02X' % img.disk_type)
    w('files = %d' % img.file_count)
    w('original_md5 = %s' % toml_str(md5(img.data)))

    folder = ''
    count_files = 0
    count_readable = 0
    count_pictures = 0
    for group in img.logical_files():
        first = group[0]
        content = img.content(group)
        size = len(content)
        name = trdos.host_name(first.name, first.type, first.start)

        if first.type == 'B':
            folder = trdos.host_escape(first.name) or '#20'
        is_hrip = content[:3] == b'HRi'

        w('')
        w('[[file]]')
        w('index = %d' % first.index)
        w('name = %s' % toml_str(first.name))
        w('type = %s' % toml_str(first.type))
        w('start = %s' % hexw(first.start))
        w('length = %d' % (first.length if len(group) == 1 else size))
        w('sectors = %d' % sum(e.sectors for e in group))
        if len(group) > 1:
            w('parts = %d' % len(group))
        w('size = %d' % size)
        w('md5 = %s' % toml_str(md5(content)))

        if not is_hrip:
            rel = paths.take(folder, name)
            w('path = %s' % toml_str(rel))
            count_readable += write_readable(out_dir, paths, rel, content, w)
            count_pictures += write_picture(out_dir, paths, rel, content, w)
            if rel in rules:
                write_rule(w, 'file.build', rules[rel])
            else:
                write_file(out_dir, rel, content)
                count_files += 1
            continue

        arc = hrip.Archive(content)
        arc_dir = paths.take('', name)      # archives are top-level folders
        w('path = %s' % toml_str(arc_dir))
        w('archive = "hrip"')
        w('')
        w('[file.hrip]')
        w('header = %s' % toml_str(arc.header.hex(' ')))
        w('catalog_sector = %d' % arc.catalog_sector)
        w('catalog_header = %s' % toml_str(arc.catalog_header.hex(' ')))
        blocks_end = max(b.end for m in arc.members for b in m.blocks)
        gap = content[blocks_end:arc.catalog_sector * trdos.SECTOR]
        cat_end = arc.catalog_sector * trdos.SECTOR + 6 + arc.count * 16
        tail = content[cat_end:]
        w('gap_after_blocks = %d  # bytes between the last block and the catalog' % len(gap))
        if any(gap):
            w('gap_bytes = %s' % toml_str(gap.hex(' ')))
        w('tail_after_catalog = %d  # bytes after the catalog up to the end of file' % len(tail))
        if any(tail):
            w('tail_bytes = %s' % toml_str(tail.hex(' ')))

        for m in arc.members:
            mdata = m.unpack()
            if len(mdata) != m.sectors * trdos.SECTOR:
                raise hrip.HripError('%s: unpacked %d bytes, %d sectors'
                                     % (m.name, len(mdata), m.sectors))
            msize = trdos.content_size(m.type, m.length, m.sectors, mdata)
            mcontent = mdata[:msize]
            ext = trdos.extension(m.type, m.start).lower()
            sub = ARCHIVE_SUBFOLDERS.get(first.name, {}).get(ext)
            mdir = arc_dir + '/' + sub if sub else arc_dir
            rel = paths.take(mdir, trdos.host_name(m.name, m.type, m.start))
            if rel not in rules:
                write_file(out_dir, rel, mcontent)
                count_files += 1
            w('')
            w('[[file.member]]')
            w('index = %d' % m.index)
            w('name = %s' % toml_str(m.name))
            w('type = %s' % toml_str(m.type))
            w('start = %s' % hexw(m.start))
            w('length = %d' % m.length)
            w('sectors = %d' % m.sectors)
            w('size = %d' % msize)
            w('md5 = %s' % toml_str(md5(mcontent)))
            w('path = %s' % toml_str(rel))
            count_readable += write_readable(out_dir, paths, rel, mcontent, w)
            count_pictures += write_picture(out_dir, paths, rel, mcontent, w)
            w('catalog = %s  # HRIP catalog record, 16 bytes'
              % toml_str(m.rec.hex(' ')))
            mslack = mdata[msize:]
            if any(mslack):
                w('slack = %s  # rest of the last sector after the content, packed into the archive'
                  % toml_str(mslack.hex(' ')))
            blocks = ', '.join(
                '{ flags = 0x%02X, unpacked = %d, packed = %d, crc_packed = 0x%04X, crc_unpacked = 0x%04X }'
                % (b.flags, b.unpacked_len, b.packed_len, b.crc_packed, b.crc_unpacked)
                for b in m.blocks)
            w('blocks = [%s]' % blocks)
            if rel in rules:
                write_rule(w, 'file.member.build', rules[rel])

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, MANIFEST), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    return count_files, count_readable, count_pictures, sum(r in rules for r in paths.all())


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    image = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_IMAGE
    out = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUT
    written, readable, pictures, kept = extract(image, out)
    print('extracted files: %d -> %s; readable texts: %d; pictures: %d; built from sources: %d'
          % (written, out, readable, pictures, kept))


if __name__ == '__main__':
    main()
