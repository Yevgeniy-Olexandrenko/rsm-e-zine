"""Builds the disk image from the manifest and checks md5 of every file.

    python tools/scripts/build.py [image.trd]

The image goes to release/2026-rebuild/3BIT_01.TRD by default.

1. A file with a [file.build] / [file.member.build] rule is built into
   build/<path>, the others are taken from assets/<path>.
2. HRIP archives are built from their files: compression by
   tools/hrust/hrust.exe, headers and catalog by tools/scripts/hrip.py.
3. The TRD image is built from the disk files (tools/scripts/trdos.py).

Size and md5 of every file and archive are checked against the manifest.
The image is read back: its files are checked against the manifest again,
the catalog and system sector against the original image. If any file
fails, no image is written. Any mismatch gives exit code 1.
"""

import glob
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib

import hrip
import trdos

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, 'assets')
BUILD = os.path.join(ROOT, 'build')
MANIFEST = os.path.join(ASSETS, 'manifest.toml')
SJASMPLUS = os.path.join(ROOT, 'tools', 'sjasmplus', 'sjasmplus.exe')
HRUST = os.path.join(ROOT, 'tools', 'hrust', 'hrust.exe')
ORIGINAL = os.path.join(ROOT, 'release', '2005-original', '3BIT_01.TRD')
DEFAULT_IMAGE = os.path.join(ROOT, 'release', '2026-rebuild', '3BIT_01.TRD')

# Text sources are UTF-8 in the repository, the assembler needs CP866.
TEXT_EXT = {'.h'}


class BuildError(Exception):
    pass


def build_sjasmplus(rule):
    """Assembles rule['source'] (--raw) from a copy of its folder.

    Any assembler error or warning is a failure.
    """
    src = os.path.join(ROOT, rule['source'])
    if not os.path.isfile(src):
        raise BuildError('source %s not found' % rule['source'])
    with tempfile.TemporaryDirectory(prefix='rsm-build-') as tmp:
        for f in glob.glob(os.path.join(os.path.dirname(src), '*')):
            if not os.path.isfile(f):
                continue
            dst = os.path.join(tmp, os.path.basename(f))
            if os.path.splitext(f)[1].lower() in TEXT_EXT:
                with open(f, 'rb') as fi:
                    text = fi.read().decode('utf-8')
                with open(dst, 'wb') as fo:
                    fo.write(text.encode('cp866'))
            else:
                shutil.copyfile(f, dst)
        out = os.path.join(tmp, 'out.bin')
        proc = subprocess.run(
            [SJASMPLUS, '--nologo', '--msg=war', '--raw=' + out, os.path.basename(src)],
            cwd=tmp, capture_output=True)
        log = (proc.stdout + proc.stderr).decode('cp866', 'replace').strip()
        if proc.returncode != 0 or 'warning' in log.lower():
            raise BuildError('sjasmplus %s:\n%s' % (rule['source'], log))
        with open(out, 'rb') as f:
            return f.read()


BUILDERS = {
    'sjasmplus': build_sjasmplus,
}


def produce(entry):
    """File content and where it came from (build or assets)."""
    rule = entry.get('build')
    asset = os.path.join(ASSETS, entry['path'])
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
    data = builder(rule)
    out = os.path.join(BUILD, entry['path'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(data)
    return data, 'build'


def check(entry, data, what):
    """Checks size and md5 against the manifest."""
    digest = hashlib.md5(data).hexdigest()
    if len(data) != entry['size'] or digest != entry['md5']:
        raise BuildError('%s: size %d, md5 %s; expected %d, %s'
                         % (what, len(data), digest, entry['size'], entry['md5']))


def pack_hrust(data):
    """Packs one block as HRiP does: (Hrust 2 stream, stored)."""
    with tempfile.TemporaryDirectory(prefix='rsm-hrust-') as tmp:
        src = os.path.join(tmp, 'in.bin')
        dst = os.path.join(tmp, 'out.bin')
        with open(src, 'wb') as f:
            f.write(data)
        proc = subprocess.run([HRUST, '-q', src, dst], capture_output=True)
        if proc.returncode != 0:
            log = (proc.stdout + proc.stderr).decode('cp866', 'replace').strip()
            raise BuildError('hrust: %s' % log)
        with open(dst, 'rb') as f:
            stream = f.read()
    # a packed stream is always shorter than the input, otherwise the block is stored
    return stream, len(stream) == len(data)


def build_hrip(entry, contents):
    """Builds an HRIP archive from its files and checks it against the manifest.

    Returns (archive, block count).
    """
    if not os.path.isfile(HRUST):
        raise BuildError('%s not found (build it: tools/hrust/build.bat)' % os.path.relpath(HRUST, ROOT))
    meta = entry['hrip']
    sources = []
    for m, data in zip(entry['member'], contents):
        # HRiP packs whole sectors: content + slack from the manifest + zeros
        slack = bytes.fromhex(m['slack']) if 'slack' in m else b''
        full = m['sectors'] * trdos.SECTOR
        if len(data) + len(slack) > full:
            raise BuildError('%s: content and slack exceed %d sectors' % (m['path'], m['sectors']))
        data = (data + slack).ljust(full, b'\0')
        sources.append(hrip.SourceFile(m['name'], m['type'], m['start'], m['length'], data))
    if 'tail_bytes' in meta:
        raise BuildError('non-zero bytes after the catalog (tail_bytes) are not supported')
    gap = bytes.fromhex(meta['gap_bytes']) if 'gap_bytes' in meta else None
    try:
        archive, blocks = hrip.build(sources, pack_hrust, gap)
    except hrip.HripError as err:
        raise BuildError(str(err))

    # checking the parts gives clearer errors than the md5 of the whole
    header = archive[:8].hex(' ')
    if header != meta['header']:
        raise BuildError('archive header %s, expected %s' % (header, meta['header']))
    cat_at = meta['catalog_sector'] * trdos.SECTOR
    for i, (m, info) in enumerate(zip(entry['member'], blocks)):
        rec = archive[cat_at + 6 + i * 16:cat_at + 6 + (i + 1) * 16].hex(' ')
        if rec != m['catalog']:
            raise BuildError('%s: catalog record %s, expected %s' % (m['path'], rec, m['catalog']))
        if info != m['blocks']:
            raise BuildError('%s: blocks %s, expected %s' % (m['path'], info, m['blocks']))
    check(entry, archive, 'archive')
    return archive, sum(len(b) for b in blocks)


def produce_checked(entry, counts):
    """produce() + md5 check, prints the result. None on failure."""
    try:
        data, origin = produce(entry)
        check(entry, data, origin)
    except BuildError as err:
        print('FAIL  %s: %s' % (entry['path'], err))
        return None
    counts[origin] += 1
    if origin == 'build':
        print('ok    %s (built: %s)' % (entry['path'], entry['build']['source']))
    return data


def build_files(manifest):
    """Builds all disk files. Returns (DiskFile list, error count)."""
    failed = 0
    counts = {'assets': 0, 'build': 0}
    disk = []
    for f in manifest['file']:
        if f.get('archive') == 'hrip':
            contents = [produce_checked(m, counts) for m in f['member']]
            bad = sum(c is None for c in contents)
            if bad:
                failed += bad + 1
                print('FAIL  %s: archive not built, its files failed' % f['path'])
                continue
            try:
                data, nblocks = build_hrip(f, contents)
            except BuildError as err:
                print('FAIL  %s: %s' % (f['path'], err))
                failed += 1
                continue
            print('ok    %s (archive: %d files, %d blocks)' % (f['path'], len(contents), nblocks))
        else:
            data = produce_checked(f, counts)
            if data is None:
                failed += 1
                continue
        disk.append(trdos.DiskFile(f['name'], f['type'], f['start'], f['length'],
                                   f['sectors'], data))
    print('files: %d from assets, %d built; errors: %d'
          % (counts['assets'], counts['build'], failed))
    return disk, failed


def verify_image(image, manifest):
    """Reads the image back and checks it against the manifest. Returns errors."""
    errors = []
    img = trdos.Image(image)
    groups = img.logical_files()
    files = manifest['file']
    if len(groups) != len(files) or len(img.entries) != manifest['disk']['files']:
        return ['image has %d files (%d entries), manifest %d (%d)'
                % (len(groups), len(img.entries), len(files), manifest['disk']['files'])]
    if img.label.rstrip(' ') != manifest['disk']['label'] or img.disk_type != manifest['disk']['disk_type']:
        errors.append('disk label or type differs from the manifest')
    for group, f in zip(groups, files):
        e = group[0]
        content = img.content(group)
        length = e.length if len(group) == 1 else len(content)
        got = (e.name, e.type, e.start, length, sum(x.sectors for x in group), len(group))
        want = (f['name'], f['type'], f['start'], f['length'], f['sectors'], f.get('parts', 1))
        if got != want:
            errors.append('%s: attributes %r, expected %r' % (f['path'], got, want))
        try:
            check(f, content, 'in image')
        except BuildError as err:
            errors.append('%s: %s' % (f['path'], err))

    # catalog without the leftovers after the last entry
    if os.path.isfile(ORIGINAL):
        with open(ORIGINAL, 'rb') as fo:
            orig = fo.read()
        n = len(img.entries) * 16
        if image[:n] != orig[:n]:
            errors.append('catalog differs from the original image')
        sysrange = slice(trdos.SYS_OFFSET, trdos.SYS_OFFSET + trdos.SECTOR)
        if image[sysrange] != orig[sysrange]:
            errors.append('system sector differs from the original image')
    else:
        errors.append('original image %s not found, catalog not checked'
                      % os.path.relpath(ORIGINAL, ROOT))
    return errors


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    target = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_IMAGE)
    with open(MANIFEST, 'rb') as f:
        manifest = tomllib.load(f)

    disk, failed = build_files(manifest)
    if failed:
        print('image not built: there are errors')
        sys.exit(1)

    d = manifest['disk']
    image = trdos.build_image(disk, d['label'], d['disk_type'])
    errors = verify_image(image, manifest)
    for err in errors:
        print('FAIL  image: %s' % err)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, 'wb') as f:
        f.write(image)
    print('image: %s, md5 %s; %s' % (
        os.path.relpath(target, ROOT).replace(os.sep, '/'), hashlib.md5(image).hexdigest(),
        'errors: %d' % len(errors) if errors else 'all checks passed'))
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
