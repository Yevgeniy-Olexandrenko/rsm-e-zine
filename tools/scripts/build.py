"""Собирает файлы по манифесту и проверяет их md5.

    python tools/scripts/build.py

Файл с правилом [file.build] / [file.member.build] собирается в
build/<path>, остальные берутся из assets/<path>. Размер и md5
сверяются с манифестом, при расхождении код выхода 1.
Образ TRD пока не собирается.
"""

import glob
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, 'assets')
BUILD = os.path.join(ROOT, 'build')
MANIFEST = os.path.join(ASSETS, 'manifest.toml')
SJASMPLUS = os.path.join(ROOT, 'tools', 'sjasmplus', 'sjasmplus.exe')

# Текстовые исходники: в репозитории UTF-8, ассемблеру нужны в CP866.
TEXT_EXT = {'.h'}


class BuildError(Exception):
    pass


def build_sjasmplus(rule):
    """Ассемблирует rule['source'] (--raw) из копии папки исходника.

    Ошибки и предупреждения ассемблера — провал.
    """
    src = os.path.join(ROOT, rule['source'])
    if not os.path.isfile(src):
        raise BuildError('нет исходника %s' % rule['source'])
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


def entries(manifest):
    """Файлы диска и файлы архивов, у которых есть своё содержимое."""
    for f in manifest['file']:
        if 'archive' in f:
            for m in f.get('member', []):
                yield m
        else:
            yield f


def produce(entry):
    """Содержимое файла и его источник (build или assets)."""
    rule = entry.get('build')
    asset = os.path.join(ASSETS, entry['path'])
    if rule is None:
        if not os.path.isfile(asset):
            raise BuildError('нет ни ассета, ни правила сборки')
        with open(asset, 'rb') as f:
            return f.read(), 'assets'
    if os.path.exists(asset):
        raise BuildError('есть правило сборки, но ассет не удалён')
    builder = BUILDERS.get(rule.get('tool'))
    if builder is None:
        raise BuildError('неизвестный инструмент сборки %r' % rule.get('tool'))
    data = builder(rule)
    out = os.path.join(BUILD, entry['path'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(data)
    return data, 'build'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open(MANIFEST, 'rb') as f:
        manifest = tomllib.load(f)

    failed = 0
    counts = {'assets': 0, 'build': 0}
    for e in entries(manifest):
        try:
            data, origin = produce(e)
        except BuildError as err:
            print('FAIL  %s: %s' % (e['path'], err))
            failed += 1
            continue
        counts[origin] += 1
        digest = hashlib.md5(data).hexdigest()
        if len(data) != e['size'] or digest != e['md5']:
            print('FAIL  %s (%s): размер %d, md5 %s; ожидалось %d, %s'
                  % (e['path'], origin, len(data), digest, e['size'], e['md5']))
            failed += 1
        elif origin == 'build':
            print('ok    %s (собран: %s)' % (e['path'], e['build']['source']))

    print('файлов: %d из assets, %d собрано; ошибок: %d'
          % (counts['assets'], counts['build'], failed))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
