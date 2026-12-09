"""Menu of the shell: windata.toml -> mWinData.asm (article table and menu windows).

    python tools/scripts/windata.py windata.toml mWinData.asm [manifest.toml]

build.py does the same for a [file.build] rule with the key "windata" and
writes mWinData.asm into the temporary folder of the assembler. The generated
text need not match the original mWinData.H; assembled with the other
sources it must give the same code. Format and limits: tools/FORMATS.md,
section 4.4.
"""

import re
import sys
import tomllib

OUTPUT = 'mWinData.asm'   # the name mMAIN!.asm includes

SCREEN_W, SCREEN_H = 32, 24
HEAD_H = 2                # header rows above the work area of a window
MAX_ITEMS = 22            # object buffer: 24 objects, 2 taken by the shell
TITLE_LEN = 20            # ReadTXT copies 20 bytes of the title
NAME_LEN = 8              # TR-DOS file name
MAIN_X_MAX = 16           # the shell puts a random X 1..16 into MainWIN


class ConfigError(Exception):
    pass


def load(path):
    """Reads windata.toml. [articles] is a table keyed by the file name
    (in TxtDATA order); it is turned into a list of {id, file, title}."""
    with open(path, 'rb') as f:
        try:
            cfg = tomllib.load(f)
        except tomllib.TOMLDecodeError as err:
            raise ConfigError('TOML: %s' % err)
    if isinstance(cfg.get('articles'), dict):
        cfg['articles'] = [dict(v, file=k) for k, v in cfg['articles'].items()]
    return cfg


def check(cfg, manifest=None):
    """Checks the limits of the shell code; returns warnings, raises ConfigError.

    With a manifest, every article must have its text in the archive.
    """
    def fail(msg, *args):
        raise ConfigError(msg % args)

    try:
        table = b''               # TxtDATA as ReadTXT searches it (CPIR)
        files = set()
        for a in cfg['articles']:
            name, title = a['file'].encode('ascii'), a['title'].encode('cp866')
            if len(name) > NAME_LEN or len(title) > TITLE_LEN:
                fail('article %s: file name or title too long', a['file'])
            if not 1 <= a['id'] <= 0xFE or a['id'] in table:
                fail('article %s: id #%02X is invalid or occurs earlier in TxtDATA',
                     a['file'], a['id'])
            table += bytes([a['id']]) + name.ljust(NAME_LEN) + title + b'\0'
            files.add(a['file'])

        labels = [w['label'] for w in cfg['window']]
        used = set()
        for n, w in enumerate(cfg['window']):
            items, opens = w['items'], w.get('opens', [])
            x = MAIN_X_MAX if n == 0 else w['x']
            if not 1 <= len(items) <= MAX_ITEMS:
                fail('window %s: %d items, allowed 1..%d', w['label'], len(items), MAX_ITEMS)
            if x + w['width'] > SCREEN_W or w['y'] + len(items) + 2 + HEAD_H > SCREEN_H:
                fail('window %s does not fit on the screen', w['label'])
            if w.get('title_tab', 0) + len(w['title']) > w['width'] - 2:
                fail('window %s: title too long', w['label'])
            for o in opens:
                if o not in labels:
                    fail('window %s opens unknown window %s', w['label'], o)
            for it in items:
                if len(it['text'].encode('cp866')) > w['width'] - 2:
                    fail('window %s: item %r too long', w['label'], it['text'])
                if 'read' in it and it['read'] not in files:
                    fail('window %s: unknown article %s', w['label'], it['read'])
                if 'open' in it and it['open'] not in opens:
                    fail('window %s: %s is not in opens', w['label'], it['open'])
                used.add(it.get('read'))
    except (KeyError, TypeError, AttributeError, UnicodeEncodeError) as err:
        raise ConfigError('wrong or missing value: %r' % err)

    warn = ['article %s is not in any menu' % f for f in sorted(files - used)]
    if manifest is not None:
        texts = {m['name'] for f in manifest['file'] if f['name'] == cfg['archive']
                 for m in f.get('member', []) if m['type'] == 't'}
        for f in sorted(files - texts):
            fail('article %s: no text in %s.hrp', f, cfg['archive'])
    return warn


# ------ mWinData.asm ------

def _str(text):
    """DB operand: the text in quotes; " and \\ (escapes in sjasmplus) as numbers."""
    parts = re.split(r'(["\\])', text)
    return ','.join('#%02X' % ord(p) if p in ('"', '\\') else '"%s"' % p
                    for p in parts if p)


def _bin(v):
    return '%' + format(v, '08b')


def generate(cfg):
    """Text of mWinData.asm (CRLF)."""
    st = cfg['style']
    ids = {a['file']: a['id'] for a in cfg['articles']}
    out = [
        ';Сгенерирован tools/scripts/windata.py из windata.toml.',
        'attr    EQU  #10',
        'tend    EQU  #00',
        'LF      EQU  #0D',
        'NotUsed EQU  #0000',
        'EmpObjT DB   tend',
        '        DW   NotUsed',
        '',
        ';------ Таблица статей ------',
    ]
    w = out.append
    for n, a in enumerate(cfg['articles']):
        w('%-8sDB   %d,%s,%s,tend' % ('TxtDATA' if n == 0 else '', a['id'],
                                     _str(a['file'].ljust(NAME_LEN)), _str(a['title'])))
    w('TxtDLen EQU  $-TxtDATA')

    for win in cfg['window']:
        lab, items, opens = win['label'], win['items'], win.get('opens', [])
        title = _str(win['title'])
        if win.get('title_tab'):
            title = '%d,%s' % (win['title_tab'], title)
        w('')
        w(';------ Окно "%s" ------' % win['title'])
        # descriptor: Y, X, height, width, colours, tabs, objects, procedures, title
        w('%sWIN DB   %d,%d,%d,%d' % (lab, win['y'], win['x'], len(items) + 2, win['width']))
        # +6 bit 7 (shell of issue 2): the arrow is put into the window when it opens
        w('        DB   %s,%s,%s,0' % (_bin(win['head_attr']), _bin(win['body_attr']),
                                       '#80' if win.get('cursor_inside') else '0'))
        w('        DW   %sOBJ,NotUsed,%sOPN,NotUsed' % (lab, lab))
        w('        DB   %s,tend' % title)
        w('%sOPN LD   HL,%sMNU' % (lab, lab))
        w('        JP   PriMenu')
        w('%sMNU DB   attr,%s' % (lab, _bin(st['text_attr'])))
        for it in items:
            w('        DB   %s,LF' % _str(it['text']))
        w('        DB   tend')
        # objects: handler (1 - ReadTXT, 2.. - open a subwindow; bit 7 in the
        # shell of issue 2 - fires by itself under the arrow), parameter,
        # Y, X, height, width, highlight colour, cursor
        w('%sOBJ' % lab)
        for row, it in enumerate(items):
            if 'read' in it:
                handler, param, light = '1', ids[it['read']], st['read_attr']
            else:
                n = 2 + opens.index(it['open'])
                handler = '#%02X' % (n | 0x80) if st.get('auto_open') else str(n)
                param, light = 0, st['open_attr']
            w('        DB   %s,%d,%d,0,1,%d,%s,0' % (handler, param, row, win['width'] - 2,
                                                   _bin(light)))
        w('        DB   tend')
        w('        DW   NotUsed,ReadTXT%s' % ''.join(',Opn' + o for o in opens))
        # subwindow openers: all but the last jump to the shared JP OpenWin
        for i, o in enumerate(opens):
            w('Opn%s LD   IX,%sWIN' % (o, o))
            if i < len(opens) - 1:
                w('        JR   %sJmp' % lab)
        if len(opens) > 1:
            w('%sJmp JP   OpenWin' % lab)
        elif opens:
            w('        JP   OpenWin')
    return '\r\n'.join(out) + '\r\n'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    try:
        cfg = load(sys.argv[1])
        manifest = None
        if len(sys.argv) == 4:
            with open(sys.argv[3], 'rb') as f:
                manifest = tomllib.load(f)
        for msg in check(cfg, manifest):
            print('warning: %s' % msg)
    except ConfigError as err:
        sys.exit('error: %s: %s' % (sys.argv[1], err))
    with open(sys.argv[2], 'w', encoding='utf-8', newline='') as f:
        f.write(generate(cfg))
    print('%s -> %s' % (sys.argv[1], sys.argv[2]))


if __name__ == '__main__':
    main()
