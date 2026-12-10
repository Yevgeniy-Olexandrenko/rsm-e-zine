"""Builds the disk images of the issues and checks every file.

    python tools/scripts/build.py [e-zine1] [e-zine2] [fantom]

Without arguments all images are built:

  e-zine1  release/e-zine1/2026-rebuild/3BIT_01.TRD from assets/e-zine1/released/
           and sources/e-zine1/restored/;
  e-zine2  release/e-zine2/2026-rebuild/3BIT_02.TRD from assets/e-zine2/unreleased/
           and sources/e-zine2/restored/;
  fantom   release/fantom/2026-rebuild/FANTOM.TRD (bonus: the FANTOM
           newspaper) from assets/fantom/.

1. A file with a [file.build] / [file.member.build] rule is built into
   build/<issue>/<path>, the others are taken from the assets folder.
   A picture *.png in the folder of the source becomes the binary block
   it describes (tools/scripts/gfx.py, Buttons.C.png -> Buttons.C).
   A rule with the key "pack" (a list of file names in that folder,
   after the pictures are converted) packs each of them into a Hrst2
   block, as HRiP stores it, for INCBIN: title.C -> title.C.hr2.
   A rule with the key "windata" first generates mWinData.asm from that
   description (tools/scripts/windata.py); a copy is kept in
   build/<issue>/generated/.
2. HRIP archives are built from their files (tools/scripts/hrip.py,
   compression by tools/hrust/hrust.exe).
3. The TRD image is built from the disk files (tools/scripts/trdos.py).

Size and md5 of every file and archive are checked against the manifest.
A value the manifest omits is computed: LENGTH = size of the file, sectors
from the size; md5 that is not in the manifest is not checked but printed
(the manifest of issue 2 has no md5 for the built files: there was no
image to take it from). The image is read back: its files are checked
against the manifest again, the catalog and system sector against the
original image, if the issue has one. The image file is written only if
all checks pass; otherwise the old file stays. Any mismatch gives exit
code 1.
"""

import glob
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib

import gfx
import hrip
import trdos
import windata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SJASMPLUS = os.path.join(ROOT, 'tools', 'sjasmplus', 'sjasmplus.exe')

# Text sources are UTF-8 in the repository, the assembler needs CP866.
TEXT_EXT = {'.asm'}


class Issue:
    """Folders and files of one issue (paths from the repository root)."""

    def __init__(self, key, assets, image, original=None):
        self.key = key
        self.assets = os.path.join(ROOT, assets)
        self.manifest = os.path.join(self.assets, 'manifest.toml')
        self.build = os.path.join(ROOT, 'build', key)
        self.image = os.path.join(ROOT, image)
        self.original = os.path.join(ROOT, original) if original else None


ISSUES = {
    'e-zine1': Issue('e-zine1', 'assets/e-zine1/released',
                     'release/e-zine1/2026-rebuild/3BIT_01.TRD',
                     'release/e-zine1/2005-release/3BIT_01.TRD'),
    'e-zine2': Issue('e-zine2', 'assets/e-zine2/unreleased',
                     'release/e-zine2/2026-rebuild/3BIT_02.TRD'),
    'fantom': Issue('fantom', 'assets/fantom',
                    'release/fantom/2026-rebuild/FANTOM.TRD'),
}


class BuildError(Exception):
    pass


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, '/')


def generate_windata(rule, tmp, manifest, issue):
    """Writes mWinData.asm generated from rule['windata'] into tmp (CP866)
    and a readable copy (UTF-8) into build/<issue>/generated/."""
    if os.path.exists(os.path.join(tmp, windata.OUTPUT)):
        raise BuildError('%s is generated from %s: it must not be in the sources folder'
                         % (windata.OUTPUT, rule['windata']))
    try:
        cfg = windata.load(os.path.join(ROOT, rule['windata']))
        for msg in windata.check(cfg, manifest):
            print('warn  %s: %s' % (rule['windata'], msg))
    except (OSError, windata.ConfigError) as err:
        raise BuildError('%s: %s' % (rule['windata'], err))
    text = windata.generate(cfg)
    with open(os.path.join(tmp, windata.OUTPUT), 'wb') as f:
        f.write(text.encode('cp866'))
    copy = os.path.join(issue.build, 'generated', windata.OUTPUT)
    os.makedirs(os.path.dirname(copy), exist_ok=True)
    with open(copy, 'wb') as f:
        f.write(text.encode('utf-8'))


def build_sjasmplus(rule, manifest, issue):
    """Assembles rule['source'] (--raw) from a copy of its folder.

    Any assembler error or warning is a failure.
    """
    src = os.path.join(ROOT, rule['source'])
    if not os.path.isfile(src):
        raise BuildError('source %s not found' % rule['source'])
    with tempfile.TemporaryDirectory(prefix='rsm-build-') as tmp:
        for f in sorted(glob.glob(os.path.join(os.path.dirname(src), '*'))):
            if os.path.isfile(f):
                copy_source(f, tmp, picture=True)
        for name in rule.get('pack', []):
            pack_source(name, tmp, rule)
        if 'windata' in rule:
            generate_windata(rule, tmp, manifest, issue)
        out = os.path.join(tmp, 'out.bin')
        proc = subprocess.run(
            [SJASMPLUS, '--nologo', '--msg=war', '--raw=' + out, os.path.basename(src)],
            cwd=tmp, capture_output=True)
        log = (proc.stdout + proc.stderr).decode('cp866', 'replace').strip()
        if proc.returncode != 0 or 'warning' in log.lower():
            raise BuildError('sjasmplus %s:\n%s' % (rule['source'], log))
        with open(out, 'rb') as f:
            return f.read()


def pack_source(name, tmp, rule):
    """Packs tmp/name into a Hrst2 block tmp/name.hr2 (HRiP format, one
    block of at most 16 KB; tools/hrust/hrust.exe)."""
    src = os.path.join(tmp, name)
    if not os.path.isfile(src):
        raise BuildError('%s: "%s" to pack is not in the sources' % (rule['source'], name))
    with open(src, 'rb') as f:
        data = f.read()
    if not 0 < len(data) <= hrip.BLOCK_SIZE:
        raise BuildError('%s: %d bytes, a block holds 1..%d' % (name, len(data), hrip.BLOCK_SIZE))
    try:
        block, _ = hrip.block(data, hrip.pack, hrip.FLAG_LAST)
    except hrip.HripError as err:
        raise BuildError('%s: %s' % (name, err))
    with open(src + '.hr2', 'wb') as f:
        f.write(block)


def copy_source(f, tmp, picture):
    """Copies a source file into tmp: .asm in CP866; with picture, a .png
    becomes the binary block it describes (tools/scripts/gfx.py,
    Buttons.C.png -> Buttons.C)."""
    name = os.path.basename(f)
    convert = picture and name.lower().endswith('.png')
    dst = os.path.join(tmp, name[:-4] if convert else name)
    if os.path.exists(dst):
        raise BuildError('%s: a file with this name is already in the sources' % rel(f))
    if convert:
        try:
            with open(f, 'rb') as fi:
                data = gfx.to_bin(fi.read())
        except gfx.GfxError as err:
            raise BuildError('%s: %s' % (rel(f), err))
        with open(dst, 'wb') as fo:
            fo.write(data)
        return
    if os.path.splitext(f)[1].lower() in TEXT_EXT:
        with open(f, 'rb') as fi:
            text = fi.read().decode('utf-8')
        with open(dst, 'wb') as fo:
            fo.write(text.encode('cp866'))
    else:
        shutil.copyfile(f, dst)


BUILDERS = {
    'sjasmplus': build_sjasmplus,
}


def produce(entry, manifest, issue):
    """File content and where it came from (build or assets)."""
    rule = entry.get('build')
    asset = os.path.join(issue.assets, entry['path'])
    if rule is None:
        if not os.path.isfile(asset):
            raise BuildError('neither an asset nor a build rule')
        with open(asset, 'rb') as f:
            return f.read(), 'assets'
    if os.path.exists(asset):
        raise BuildError('build rule present, but the asset is not deleted')
    builder = BUILDERS.get(rule.get('tool'))
    if builder is None:
        raise BuildError('unknown build tool %r' % rule.get('tool'))
    data = builder(rule, manifest, issue)
    out = os.path.join(issue.build, entry['path'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(data)
    return data, 'build'


def check(entry, data, what):
    """Checks size and md5 against the manifest (those of them it has)."""
    digest = hashlib.md5(data).hexdigest()
    if len(data) != entry.get('size', len(data)) or digest != entry.get('md5', digest):
        raise BuildError('%s: size %d, md5 %s; expected %s, %s'
                         % (what, len(data), digest, entry.get('size', '-'),
                            entry.get('md5', '-')))


def complete(entry, data):
    """The entry with the values the manifest may omit, computed from data:
    size, md5, LENGTH (= size) and sectors (to hold the content: a BASIC
    file with code after the program is longer than its LENGTH)."""
    full = dict(entry)
    full.setdefault('size', len(data))
    full.setdefault('md5', hashlib.md5(data).hexdigest())
    full.setdefault('length', len(data))
    full.setdefault('sectors', (full['size'] + trdos.SECTOR - 1) // trdos.SECTOR)
    return full


def build_hrip(entry, members):
    """Builds an HRIP archive from its files (completed member entries and
    contents) and checks it against the manifest.

    Returns (archive, block count).
    """
    meta = entry.get('hrip')
    sources = []
    for m, data in members:
        # HRiP packs whole sectors: content + slack from the manifest + zeros
        slack = bytes.fromhex(m['slack']) if 'slack' in m else b''
        full = m['sectors'] * trdos.SECTOR
        if len(data) + len(slack) > full:
            raise BuildError('%s: content and slack exceed %d sectors' % (m['path'], m['sectors']))
        data = (data + slack).ljust(full, b'\0')
        sources.append(hrip.SourceFile(m['name'], m['type'], m['start'], m['length'], data))
    if meta and 'tail_bytes' in meta:
        raise BuildError('non-zero bytes after the catalog (tail_bytes) are not supported')
    gap = bytes.fromhex(meta['gap_bytes']) if meta and 'gap_bytes' in meta else None
    try:
        archive, blocks = hrip.build(sources, hrip.pack, gap)
    except hrip.HripError as err:
        raise BuildError(str(err))

    if meta:
        # checking the parts gives clearer errors than the md5 of the whole
        header = archive[:8].hex(' ')
        if header != meta['header']:
            raise BuildError('archive header %s, expected %s' % (header, meta['header']))
        cat_at = meta['catalog_sector'] * trdos.SECTOR
        for i, ((m, _), info) in enumerate(zip(members, blocks)):
            rec = archive[cat_at + 6 + i * 16:cat_at + 6 + (i + 1) * 16].hex(' ')
            if rec != m['catalog']:
                raise BuildError('%s: catalog record %s, expected %s' % (m['path'], rec, m['catalog']))
            if info != m['blocks']:
                raise BuildError('%s: blocks %s, expected %s' % (m['path'], info, m['blocks']))
    check(entry, archive, 'archive')
    return archive, sum(len(b) for b in blocks)


def md5_note(entry, data):
    """For a file whose md5 the manifest does not give: its md5 to print."""
    if 'md5' in entry:
        return ''
    return ', md5 %s not in the manifest' % hashlib.md5(data).hexdigest()


def produce_checked(entry, counts, manifest, issue):
    """produce() + md5 check, prints the result. None on failure."""
    try:
        data, origin = produce(entry, manifest, issue)
        check(entry, data, origin)
    except BuildError as err:
        print('FAIL  %s: %s' % (entry['path'], err))
        return None
    counts[origin] += 1
    if origin == 'build':
        rule = entry['build']
        print('ok    %s (built: %s%s)' % (entry['path'], ', '.join(
            rule[k] for k in ('source', 'windata') if k in rule), md5_note(entry, data)))
    return data


def build_files(manifest, issue):
    """Builds all disk files.

    Returns (list of (completed entry, DiskFile), error count).
    """
    failed = 0
    counts = {'assets': 0, 'build': 0}
    disk = []
    for f in manifest['file']:
        if f.get('archive') == 'hrip':
            contents = [produce_checked(m, counts, manifest, issue) for m in f['member']]
            bad = sum(c is None for c in contents)
            if bad:
                failed += bad + 1
                print('FAIL  %s: archive not built, its files failed' % f['path'])
                continue
            members = [(complete(m, c), c) for m, c in zip(f['member'], contents)]
            try:
                data, nblocks = build_hrip(f, members)
            except BuildError as err:
                print('FAIL  %s: %s' % (f['path'], err))
                failed += 1
                continue
            print('ok    %s (archive: %d files, %d blocks, %d bytes%s)'
                  % (f['path'], len(contents), nblocks, len(data), md5_note(f, data)))
        else:
            data = produce_checked(f, counts, manifest, issue)
            if data is None:
                failed += 1
                continue
        full = complete(f, data)
        try:
            dfile = trdos.DiskFile(full['name'], full['type'], full['start'], full['length'],
                                   full['sectors'], data)
            full.setdefault('parts', len(dfile.entries()))
        except ValueError as err:
            print('FAIL  %s: %s' % (f['path'], err))
            failed += 1
            continue
        disk.append((full, dfile))
    print('files: %d from assets, %d built; errors: %d'
          % (counts['assets'], counts['build'], failed))
    return disk, failed


def verify_image(image, files, manifest, issue):
    """Reads the image back and checks it against the completed manifest
    entries. Returns errors."""
    errors = []
    img = trdos.Image(image)
    groups = img.logical_files()
    entries = manifest['disk'].get('files', sum(f['parts'] for f in files))
    if len(groups) != len(files) or len(img.entries) != entries:
        return ['image has %d files (%d entries), manifest %d (%d)'
                % (len(groups), len(img.entries), len(files), entries)]
    if img.label.rstrip(' ') != manifest['disk']['label'] or img.disk_type != manifest['disk']['disk_type']:
        errors.append('disk label or type differs from the manifest')
    for group, f in zip(groups, files):
        e = group[0]
        content = img.content(group)
        length = e.length if len(group) == 1 else len(content)
        got = (e.name, e.type, e.start, length, sum(x.sectors for x in group), len(group))
        want = (f['name'], f['type'], f['start'], f['length'], f['sectors'], f['parts'])
        if got != want:
            errors.append('%s: attributes %r, expected %r' % (f['path'], got, want))
        try:
            check(f, content, 'in image')
        except BuildError as err:
            errors.append('%s: %s' % (f['path'], err))

    if issue.original is None:
        return errors
    # catalog without the leftovers after the last entry
    if not os.path.isfile(issue.original):
        errors.append('original image %s not found, catalog not checked' % rel(issue.original))
        return errors
    with open(issue.original, 'rb') as fo:
        orig = fo.read()
    n = len(img.entries) * 16
    if image[:n] != orig[:n]:
        errors.append('catalog differs from the original image')
    sysrange = slice(trdos.SYS_OFFSET, trdos.SYS_OFFSET + trdos.SECTOR)
    if image[sysrange] != orig[sysrange]:
        errors.append('system sector differs from the original image')
    return errors


def build_issue(issue):
    """Builds and writes the image of one issue. Returns True on success."""
    print('== %s: %s' % (issue.key, rel(issue.image)))
    with open(issue.manifest, 'rb') as f:
        manifest = tomllib.load(f)

    files, failed = build_files(manifest, issue)
    if failed:
        print('image not built: there are errors')
        return False

    d = manifest['disk']
    try:
        image = trdos.build_image([df for _, df in files], d['label'], d['disk_type'])
        errors = verify_image(image, [f for f, _ in files], manifest, issue)
    except ValueError as err:
        errors = [str(err)]
    if errors:
        for err in errors:
            print('FAIL  image: %s' % err)
        print('image not written: errors: %d; %s is left as it was'
              % (len(errors), rel(issue.image)))
        return False
    os.makedirs(os.path.dirname(issue.image), exist_ok=True)
    with open(issue.image, 'wb') as f:
        f.write(image)
    img = trdos.Image(image)
    print('image: %s, md5 %s, %d free sectors; all checks passed'
          % (rel(issue.image), hashlib.md5(image).hexdigest(), img.free_sectors))
    return True


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    keys = sys.argv[1:] or list(ISSUES)
    unknown = [k for k in keys if k not in ISSUES]
    if unknown:
        sys.exit('unknown issue %s; known: %s' % (', '.join(unknown), ', '.join(ISSUES)))
    ok = [build_issue(ISSUES[k]) for k in keys]
    if not all(ok):
        sys.exit(1)


if __name__ == '__main__':
    main()
