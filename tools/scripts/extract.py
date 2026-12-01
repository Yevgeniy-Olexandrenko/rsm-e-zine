"""Извлекает все файлы из образа TRD (включая содержимое HRIP-архивов)
в каталог ассетов и пишет манифест.

    python tools/scripts/extract.py [образ.trd] [каталог_ассетов]

По умолчанию: release/2005-original/3BIT_01.TRD -> assets/.

Правила раскладки (см. tools/FORMATS.md, раздел 6):
  * каждый BASIC-файл (тип B) открывает папку с именем этого файла;
  * все файлы после него до следующего BASIC кладутся в ту же папку;
  * HRIP-архив распаковывается в подпапку с именем архива (имя.hrp);
  * для некоторых архивов файлы внутри раскладываются по подпапкам
    по расширению (ARCHIVE_SUBFOLDERS).

Перед извлечением удаляются файлы, перечисленные в старом манифесте.
"""

import hashlib
import os
import sys
import tomllib

import hrip
import trdos

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_IMAGE = os.path.join(ROOT, 'release', '2005-original', '3BIT_01.TRD')
DEFAULT_OUT = os.path.join(ROOT, 'assets')
MANIFEST = 'manifest.toml'

# Имя архива (TR-DOS) -> {расширение: подпапка}. Расширение без учёта
# регистра. Файлы с другими расширениями лежат в корне папки архива.
ARCHIVE_SUBFOLDERS = {
    '3bitdata': {
        'm': 'music',
        'scr': 'screen',
        'txt': 'text',
        'spr': 'text',
        'c': 'code',
    },
}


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
    """Следит за уникальностью имён (без учёта регистра, как в Windows)."""

    def __init__(self):
        self.used = set()

    def take(self, folder, name):
        stem, dot, ext = name.rpartition('.')
        candidate, n = name, 1
        while (folder + '/' + candidate).lower() in self.used:
            candidate = '%s[%d]%s%s' % (stem, n, dot, ext)
            n += 1
        path = (folder + '/' + candidate) if folder else candidate
        self.used.add(path.lower())
        return path


def write_file(out_dir, rel, data):
    full = os.path.join(out_dir, *rel.split('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'wb') as f:
        f.write(data)


def clean_previous(out_dir):
    """Удаляет файлы из старого манифеста и опустевшие папки."""
    path = os.path.join(out_dir, MANIFEST)
    if not os.path.exists(path):
        return
    with open(path, 'rb') as f:
        old = tomllib.load(f)
    dirs = set()
    for entry in old.get('file', []):
        for item in [entry] + entry.get('member', []):
            if item.get('archive'):
                continue
            full = os.path.join(out_dir, *item['path'].split('/'))
            if os.path.isfile(full):
                os.remove(full)
            d = os.path.dirname(full)
            while os.path.normcase(d) != os.path.normcase(os.path.abspath(out_dir)):
                dirs.add(d)
                d = os.path.dirname(d)
    for d in sorted(dirs, key=len, reverse=True):
        if os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)


def extract(image_path, out_dir):
    clean_previous(out_dir)
    img = trdos.Image.load(image_path)
    paths = Paths()
    lines = []
    w = lines.append

    w('# Манифест образа «3BiT» #01.')
    w('# Сгенерирован tools/scripts/extract.py из %s.' % os.path.relpath(image_path, ROOT).replace('\\', '/'))
    w('# Источник истины для сборки: порядок, имена и атрибуты TR-DOS, контрольные суммы.')
    w('# Числа START/LENGTH — как в каталоге TR-DOS; path — относительно assets/.')
    w('')
    w('[disk]')
    w('label = %s' % toml_str(img.label))
    w('disk_type = 0x%02X' % img.disk_type)
    w('files = %d' % img.file_count)
    w('original_md5 = %s' % toml_str(md5(img.data)))

    folder = ''
    count_files = 0
    for group in img.logical_files():
        first = group[0]
        data = b''.join(img.sectors_of(e) for e in group)
        if len(group) > 1:
            # Большой файл: части по 65280 байт, содержимое — сумма LENGTH.
            size = sum(e.length for e in group)
            for e in group[:-1]:
                assert e.length == trdos.MAX_PART and e.sectors == 255
            last = group[-1]
            size = trdos.MAX_PART * (len(group) - 1) + trdos.content_size(
                last.type, last.length, last.sectors, img.sectors_of(last))
        else:
            size = trdos.content_size(first.type, first.length, first.sectors, data)
        content = data[:size]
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
            write_file(out_dir, rel, content)
            w('path = %s' % toml_str(rel))
            count_files += 1
            continue

        arc = hrip.Archive(content)
        arc_dir = paths.take(folder, name)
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
        # Промежутки внутри файла архива: если не нули, их нужно воспроизвести.
        w('gap_after_blocks = %d  # байт между концом последнего блока и каталогом' % len(gap))
        if any(gap):
            w('gap_bytes = %s' % toml_str(gap.hex(' ')))
        w('tail_after_catalog = %d  # байт после каталога до конца файла' % len(tail))
        if any(tail):
            w('tail_bytes = %s' % toml_str(tail.hex(' ')))

        for m in arc.members:
            mdata = m.unpack()
            if len(mdata) != m.sectors * trdos.SECTOR:
                raise hrip.HripError('%s: распаковано %d байт, секторов %d'
                                     % (m.name, len(mdata), m.sectors))
            msize = trdos.content_size(m.type, m.length, m.sectors, mdata)
            mcontent = mdata[:msize]
            ext = trdos.extension(m.type, m.start).lower()
            sub = ARCHIVE_SUBFOLDERS.get(first.name, {}).get(ext)
            mdir = arc_dir + '/' + sub if sub else arc_dir
            rel = paths.take(mdir, trdos.host_name(m.name, m.type, m.start))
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
            w('catalog = %s  # запись каталога HRIP, 16 байт'
              % toml_str(m.rec.hex(' ')))
            blocks = ', '.join(
                '{ flags = 0x%02X, unpacked = %d, packed = %d, unknown = %s }'
                % (b.flags, b.unpacked_len, b.packed_len, toml_str(b.unknown.hex(' ')))
                for b in m.blocks)
            w('blocks = [%s]' % blocks)

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, MANIFEST), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    return count_files


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    image = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_IMAGE
    out = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_OUT
    n = extract(image, out)
    print('извлечено файлов: %d -> %s' % (n, out))


if __name__ == '__main__':
    main()
