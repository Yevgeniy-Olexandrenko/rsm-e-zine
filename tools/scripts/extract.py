"""Extracts all files from a TRD image (including HRIP archive contents)
into the assets folder and writes the manifest.

    python tools/scripts/extract.py [image.trd] [assets_folder]

Default: release/2005-release/3BIT_01.TRD -> assets/2005-release/.

Layout (see tools/FORMATS.md, section 6):
  * each BASIC file (type B) opens a folder named after it;
  * the files after it, up to the next BASIC, go to the same folder;
  * an HRIP archive belongs to no BASIC file: it is unpacked into a
    top-level folder named after it (name.hrp), as a directory of its files;
  * files of 3bitdata.hrp are sorted into subfolders by extension
    (ARCHIVE_SUBFOLDERS);
  * next to each article (a text of an archive in ARTICLE_ARCHIVES) its
    page is written: name.html, the text as the viewer of the magazine shows
    it, with its sprites and font (see textmaker.py); the title comes from
    the table of articles of the shell (TxtDATA); the manifest names the
    page in "html"; a folder with two or more pages gets index.html, a menu
    of the articles as in the shell (windata.toml) beside the chosen one;
    the archive entry names it in "index_html";
  * next to each other text (.txt) a cleaned copy for reading on PC is
    written (name.utf8.txt, see textmaker.py), next to each ALASM source
    (.H) its text (name.utf8.txt, see alasm.py); the manifest names it in
    "readable";
  * next to each file of a screen size (6912 or 6144 bytes) its picture
    for viewing is written: name + ".png" (scr2png.py); the manifest names
    it in "picture".

Files listed in the old manifest are deleted first. Build rules
([file.build], [file.member.build]) of the old manifest are kept, and
files with such rules are not written to the assets.
"""

import hashlib
import os
import re
import sys
import tomllib

import alasm
import hrip
import textmaker
import trdos
import scr2png
import windata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_IMAGE = os.path.join(ROOT, 'release', '2005-release', '3BIT_01.TRD')
DEFAULT_OUT = os.path.join(ROOT, 'assets', '2005-release')
MANIFEST = 'manifest.toml'

# Archive name (TR-DOS) -> {extension: subfolder}, extension case-insensitive.
# Files with other extensions stay in the archive folder itself.
ARCHIVE_SUBFOLDERS = {
    '3bitdata': {'m': 'music', 'scr': 'screen', 'txt': 'text', 'spr': 'text', 'c': 'code'},
}
# Archives with the articles of the magazine: archive name (TR-DOS) -> font
# of the viewer (TR-DOS name and type, FntName in mMAIN!.H). Each text
# (type t) of such an archive is an article; its sprites and additional
# text are the files of types s and a with the same name.
ARTICLE_ARCHIVES = {
    '3bitdata': ('FntNabor', 'C'),
}
ARTICLE_TYPE, SPRITES_TYPE, EXTRA_TYPE = 't', 's', 'a'
# Menu of the shell: the index of the articles follows it (load_menu).
WINDATA = os.path.join(ROOT, 'sources', 'restored', 'windata.toml')
INDEX_GENERATOR = 'tools/scripts/extract.py'
READABLE_EXT = 'txt'            # other texts get a readable copy
READABLE_SUFFIX = textmaker.READABLE_SUFFIX
PAGE_SUFFIX = textmaker.PAGE_SUFFIX
PICTURE_SUFFIX = '.png'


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
    """Writes the readable copy of a text or an ALASM source next to it,
    adds "readable" to the manifest."""
    folder, _, name = rel.rpartition('/')
    stem, dot, ext = name.rpartition('.')
    if dot and ext.lower() == READABLE_EXT:
        text = textmaker.to_readable(content)
    elif dot and ext.lower() == 'h' and alasm.is_source(content):
        text = alasm.to_text(content)
    else:
        return 0
    readable = paths.take(folder, stem + READABLE_SUFFIX)
    write_file(out_dir, readable, text)
    w('readable = %s  # cleaned copy for reading, not used by the build' % toml_str(readable))
    return 1


def write_picture(out_dir, paths, rel, content, w):
    """Writes the PNG of a screen next to it, adds "picture" to the manifest."""
    if len(content) not in scr2png.SIZES:
        return 0
    folder, _, name = rel.rpartition('/')
    picture = paths.take(folder, name + PICTURE_SUFFIX)
    write_file(out_dir, picture, scr2png.to_png(content))
    w('picture = %s  # PNG for viewing, not used by the build' % toml_str(picture))
    return 1


def article_title(blobs, name):
    """Title of an article from the table TxtDATA of the shell (FORMATS.md,
    section 4.4): a record is id, file name (8 bytes), title, #00. Searched
    in the files of the disk; None if there is no such record."""
    pattern = re.compile(rb'[\x01-\xFE]' + re.escape(trdos.encode_name(name))
                         + rb'([\x20-\xFF]{1,64}?)\x00')
    for blob in blobs:
        found = pattern.search(blob)
        if found:
            return ''.join(textmaker.CHARMAP[c] for c in found.group(1))
    return None


def write_page(out_dir, paths, rel, content, article, w):
    """Writes the page of an article next to its text, adds "html" to the
    manifest. article: sprites, font, title and source line of the page."""
    folder, _, name = rel.rpartition('/')
    page = paths.take(folder, name.rpartition('.')[0] + PAGE_SUFFIX)
    home = textmaker.home_url(os.path.join(out_dir, *page.split('/')))
    write_file(out_dir, page, textmaker.to_html(content, home=home, **article))
    w('html = %s  # article page for viewing, not used by the build' % toml_str(page))
    return page


def write_index(out_dir, paths, folder, pages, menu, font, title):
    """Writes index.html of a folder with two or more article pages, by the
    menu of the shell if there is one. pages: {TR-DOS name: page path}.
    Returns the path of the index or None."""
    if len(pages) < 2:
        return None
    hrefs = {name: page.rpartition('/')[2] for name, page in pages.items()}
    if menu:
        tree = menu_tree(menu, hrefs)
    else:
        tree = [('group', title, textmaker.INDEX_ATTR,
                 [('page', name, href) for name, href in hrefs.items()])]
    index = paths.take(folder, textmaker.INDEX_NAME)
    write_file(out_dir, index, textmaker.index_html(title, tree, font, INDEX_GENERATOR))
    return index


def load_menu(archive):
    """The menu of the shell (sources/restored/windata.toml, FORMATS.md,
    section 4.4) if it describes this archive, else None."""
    if not os.path.exists(WINDATA):
        return None
    cfg = windata.load(WINDATA)
    return cfg if cfg['archive'] == archive else None


def menu_tree(menu, pages):
    """The contents of the magazine as a tree for textmaker.index_html():
    windows are groups (label — the item that opens the window, the root —
    the window title; colour — the attribute of the window title), items are
    pages. pages: {TR-DOS name: href}; items without a page are dropped,
    pages without an item go to the end."""
    windows = {w['label']: w for w in menu['window']}
    used = set()

    def items(window, path):
        out = []
        for it in window['items']:
            if 'read' in it:
                if it['read'] in pages:
                    out.append(('page', it['text'], pages[it['read']]))
                    used.add(it['read'])
            elif it['open'] not in path:
                sub = windows[it['open']]
                nodes = items(sub, path | {it['open']})
                if nodes:
                    out.append(('group', it['text'], sub['head_attr'], nodes))
        return out

    root = menu['window'][0]
    nodes = items(root, {root['label']})
    nodes += [('page', name, href) for name, href in pages.items() if name not in used]
    return [('group', root['title'], root['head_attr'], nodes)]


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
            if item.get('archive'):             # a folder; its indexes of articles
                rels = list(item.get('index_html', []))
            else:
                if 'build' in item:
                    rules[item['path']] = item['build']
                rels = [item['path'], item.get('readable'), item.get('picture'), item.get('html')]
            for rel in rels:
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
    """Returns (files written, readable copies, article pages, pictures,
    build rules kept)."""
    rules = clean_previous(out_dir)
    img = trdos.Image.load(image_path)
    groups = [(group, img.content(group)) for group in img.logical_files()]
    disk_files = [content for _, content in groups if content[:3] != b'HRi']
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
    count_pages = 0
    count_pictures = 0
    for group, content in groups:
        first = group[0]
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
        index_at = len(lines)       # index_html goes here, once the pages are known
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

        unpacked = []
        for m in arc.members:
            mdata = m.unpack()
            if len(mdata) != m.sectors * trdos.SECTOR:
                raise hrip.HripError('%s: unpacked %d bytes, %d sectors'
                                     % (m.name, len(mdata), m.sectors))
            msize = trdos.content_size(m.type, m.length, m.sectors, mdata)
            unpacked.append((m, mdata, msize))
        # Articles: the font of the viewer and the members by name and type.
        members = {(m.name, m.type): (m, mdata[:msize]) for m, mdata, msize in unpacked}
        font = members.get(ARTICLE_ARCHIVES.get(first.name), (None, None))[1]

        pages = {}                  # folder -> {TR-DOS name: page path}
        for m, mdata, msize in unpacked:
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
            if font and m.type == ARTICLE_TYPE:
                spr_member, sprites = members.get((m.name, SPRITES_TYPE), (None, b''))
                extra_member, extra = members.get((m.name, EXTRA_TYPE), (None, b''))
                files = [f for f in (m, spr_member, extra_member) if f]
                article = {
                    'sprites': sprites,
                    'extra': extra,
                    'font': font,
                    'title': article_title(disk_files, m.name) or m.name,
                    'source': '%s, %s: %s' % (
                        os.path.basename(image_path), name,
                        ' + '.join(trdos.host_name(f.name, f.type, f.start) for f in files)),
                }
                page = write_page(out_dir, paths, rel, mcontent, article, w)
                pages.setdefault(page.rpartition('/')[0], {})[m.name] = page
                count_pages += 1
            else:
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

        menu = load_menu(first.name) if pages else None
        indexes = [index for folder, folder_pages in pages.items()
                   if (index := write_index(out_dir, paths, folder, folder_pages, menu, font,
                                           img.label.strip()))]
        if indexes:
            lines.insert(index_at, 'index_html = [%s]  # index of the article pages, for viewing'
                         % ', '.join(toml_str(i) for i in indexes))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, MANIFEST), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    return (count_files, count_readable, count_pages, count_pictures,
            sum(r in rules for r in paths.all()))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    image = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_IMAGE
    out = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUT
    written, readable, pages, pictures, kept = extract(image, out)
    print('extracted files: %d -> %s; readable texts: %d; article pages: %d; pictures: %d;'
          ' built from sources: %d' % (written, out, readable, pages, pictures, kept))


if __name__ == '__main__':
    main()
