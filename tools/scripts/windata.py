"""Menu of the shell: windata.toml -> mWinData.H (article table and menu windows).

    python tools/scripts/windata.py windata.toml mWinData.H [manifest.toml]

build.py does the same for a [file.build] rule with the key "windata": it
writes mWinData.H into the temporary folder of the assembler. With a manifest,
the texts of the articles are looked up in the archive named by "archive".

The description is checked against the limits of the shell code (window
descriptor, object table, ReadTXT). Format and limits: tools/FORMATS.md,
section 4.4.
"""

import re
import sys
import tomllib

OUTPUT = 'mWinData.H'     # the name mMAIN!.H includes

SCREEN_W, SCREEN_H = 32, 24
HEAD_H = 2                # HdHeigh: header rows above the work area
MAX_ITEMS = 22            # NewObjB DEFS 24*8: 8 bytes per object + 9 bytes of MKObjXY
TITLE_LEN = 20            # ReadTXT copies 20 bytes of the title into TxtHead
NAME_LEN = 8              # TR-DOS file name
MAIN_X_MAX = 16           # StartEZ puts a random X 1..16 into MainWIN
ROOT_LABEL = 'Main'       # mMAIN!.H opens MainWIN
RESERVED = {'View', 'Menu', 'Syst'}   # windows defined in mMAIN!.H

TOP_KEYS = {'archive': str, 'articles': list, 'style': dict, 'window': list}
STYLE_KEYS = ('text_attr', 'read_attr', 'open_attr')
ARTICLE_KEYS = ('id', 'file', 'title')
WINDOW_KEYS = ('label', 'x', 'y', 'width', 'head_attr', 'body_attr', 'title', 'items')
WINDOW_OPTIONAL = ('title_tab', 'opens')
LABEL_RE = re.compile(r'[A-Za-z][A-Za-z0-9_]*$')


class ConfigError(Exception):
    pass


# ------ description: structure ------

def _table(obj, what, required, optional=()):
    if not isinstance(obj, dict):
        raise ConfigError('%s: expected a table' % what)
    unknown = sorted(set(obj) - set(required) - set(optional))
    if unknown:
        raise ConfigError('%s: unknown key %s' % (what, ', '.join(unknown)))
    missing = [k for k in required if k not in obj]
    if missing:
        raise ConfigError('%s: missing key %s' % (what, ', '.join(missing)))


def _int(obj, key, what, lo=0, hi=255):
    v = obj[key]
    if not isinstance(v, int) or isinstance(v, bool) or not lo <= v <= hi:
        raise ConfigError('%s: %s must be an integer %d..%d' % (what, key, lo, hi))
    return v


def _text(obj, key, what, limit=None, ascii_only=False):
    """String value: CP866, no control codes, not empty; returns its bytes."""
    v = obj[key]
    if not isinstance(v, str) or not v:
        raise ConfigError('%s: %s must be a non-empty string' % (what, key))
    try:
        raw = v.encode('ascii' if ascii_only else 'cp866')
    except UnicodeEncodeError:
        raise ConfigError('%s: %s %r: characters outside %s'
                          % (what, key, v, 'ASCII' if ascii_only else 'CP866'))
    if any(b < 0x20 or b == 0x7F for b in raw):
        raise ConfigError('%s: %s %r: control characters' % (what, key, v))
    if limit is not None and len(raw) > limit:
        raise ConfigError('%s: %s %r is longer than %d' % (what, key, v, limit))
    return raw


def load(path):
    """Reads and checks the structure of the description (keys and types)."""
    with open(path, 'rb') as f:
        try:
            cfg = tomllib.load(f)
        except tomllib.TOMLDecodeError as err:
            raise ConfigError('TOML: %s' % err)
    _table(cfg, 'windata', TOP_KEYS)
    for key, kind in TOP_KEYS.items():
        if not isinstance(cfg[key], kind):
            raise ConfigError('%s: wrong type' % key)
    _table(cfg['style'], 'style', STYLE_KEYS)
    for key in STYLE_KEYS:
        _int(cfg['style'], key, 'style')
    for n, a in enumerate(cfg['articles']):
        _table(a, 'article %d' % (n + 1), ARTICLE_KEYS)
    for n, w in enumerate(cfg['window']):
        _table(w, 'window %d' % (n + 1), WINDOW_KEYS, WINDOW_OPTIONAL)
        if not isinstance(w['items'], list) or not isinstance(w.get('opens', []), list):
            raise ConfigError('window %s: items and opens must be arrays' % w['label'])
        for it in w['items']:
            _table(it, 'window %s, item' % w['label'], ('text',), ('read', 'open'))
    return cfg


# ------ description: limits of the shell ------

def check(cfg, manifest=None):
    """Checks the description against the shell code.

    Raises ConfigError on errors, returns warnings (unused articles and
    windows). With a manifest, every article must have its text (type t)
    in the archive cfg['archive'].
    """
    warn = []
    by_file = {}
    table = bytearray()            # TxtDATA as ReadTXT sees it
    for a in cfg['articles']:
        what = 'article %r' % a.get('file')
        name = _text(a, 'file', what, NAME_LEN, ascii_only=True)
        title = _text(a, 'title', what, TITLE_LEN)
        aid = _int(a, 'id', what, 1, 0xFE)   # #FF: LastTXT, "nothing loaded yet"
        if a['file'] in by_file:
            raise ConfigError('%s: duplicate file' % what)
        # ReadTXT finds the entry with CPIR over the whole table
        if aid in table:
            raise ConfigError('%s: byte #%02X occurs earlier in TxtDATA, ReadTXT '
                              'would find the wrong entry' % (what, aid))
        by_file[a['file']] = a
        table += bytes([aid]) + name.ljust(NAME_LEN) + title + b'\0'

    wins = cfg['window']
    if not wins or wins[0]['label'] != ROOT_LABEL:
        raise ConfigError('the first (root) window must have label %r' % ROOT_LABEL)
    by_label = {}
    for w in wins:
        lab = w['label']
        if not isinstance(lab, str) or not LABEL_RE.match(lab):
            raise ConfigError('window label %r is not an assembler label' % lab)
        if lab in by_label or lab in RESERVED:
            raise ConfigError('window label %r is used twice or taken by mMAIN!.H' % lab)
        by_label[lab] = w

    used, opened = set(), {}
    for n, w in enumerate(wins):
        lab, items, opens = w['label'], w['items'], w.get('opens', [])
        what = 'window %s' % lab
        x, y = _int(w, 'x', what, 0, 31), _int(w, 'y', what, 0, 23)
        width = _int(w, 'width', what, 3, SCREEN_W)
        _int(w, 'head_attr', what)
        _int(w, 'body_attr', what)
        tab = _int(w, 'title_tab', what, 0, 0x1F) if 'title_tab' in w else 0
        title = _text(w, 'title', what)
        inner = width - 2
        if not 1 <= len(items) <= MAX_ITEMS:
            raise ConfigError('%s: %d items, allowed 1..%d' % (what, len(items), MAX_ITEMS))
        x_max = MAIN_X_MAX if n == 0 else x
        if x_max + width > SCREEN_W or y + len(items) + 2 + HEAD_H > SCREEN_H:
            raise ConfigError('%s does not fit on the screen' % what)
        if tab + len(title) > inner:
            raise ConfigError('%s: title with its tab is longer than %d' % (what, inner))
        for o in opens:
            if o not in by_label or o == ROOT_LABEL:
                raise ConfigError('%s: opens unknown window %r' % (what, o))
            if o in opened:
                raise ConfigError('window %s is opened from %s and %s' % (o, opened[o], lab))
            opened[o] = lab
        for it in items:
            iwhat = '%s, item %r' % (what, it['text'])
            _text(it, 'text', iwhat, inner)
            if ('read' in it) == ('open' in it):
                raise ConfigError('%s: needs exactly one of read and open' % iwhat)
            if 'read' in it:
                if it['read'] not in by_file:
                    raise ConfigError('%s: unknown article %r' % (iwhat, it['read']))
                used.add(it['read'])
            elif it['open'] not in opens:
                raise ConfigError('%s: window %r is not in opens' % (iwhat, it['open']))
        for o in opens:
            if not any(it.get('open') == o for it in items):
                warn.append('%s: %s is in opens, but no item opens it' % (what, o))
    for w in wins[1:]:
        if w['label'] not in opened:
            warn.append('window %s is never opened' % w['label'])
    for a in cfg['articles']:
        if a['file'] not in used:
            warn.append('article %s is not in any menu' % a['file'])

    if manifest is not None:
        arc = [f for f in manifest['file'] if f['name'] == cfg['archive'] and 'member' in f]
        if not arc:
            raise ConfigError('archive %r is not in the manifest' % cfg['archive'])
        texts = {m['name'] for m in arc[0]['member'] if m['type'] == 't'}
        for a in cfg['articles']:
            if a['file'] not in texts:
                raise ConfigError('article %r: no text in %s.hrp' % (a['file'], cfg['archive']))
        for t in sorted(texts - set(by_file)):
            warn.append('text %s in %s.hrp is not in the article table' % (t, cfg['archive']))
    return warn


# ------ mWinData.H ------

def _str(text):
    """DB operand: the string in quotes; " and \\ (escapes in sjasmplus) as numbers."""
    parts, run = [], ''
    for ch in text:
        if ch in '"\\':
            if run:
                parts.append('"%s"' % run)
                run = ''
            parts.append('#%02X' % ord(ch))
        else:
            run += ch
    if run:
        parts.append('"%s"' % run)
    return ','.join(parts)


def _num(v):
    return '#%02X' % v if v >= 0x80 else '%02d' % v


def _bin(v):
    return '%' + format(v, '08b')


def _label(name=''):
    return name.ljust(7) + ' '


def generate(cfg):
    """Text of mWinData.H (CRLF). The description must have passed check()."""
    st = cfg['style']
    ids = {a['file']: a['id'] for a in cfg['articles']}
    out = []
    w = out.append
    w(';Сгенерирован tools/scripts/windata.py из windata.toml: не редактировать,')
    w(';правки вносятся в windata.toml.')
    w('')
    w(';------ Рабочие определения кодов и адресов ------')
    w('LF      EQU  #0D')
    w('attr    EQU  #10')
    w('tend    EQU  #00')
    w('EmpObjT DB   tend')
    w('        DW   NotUsed')
    w('NotUsed EQU  #0000')
    w('')
    w(';------ Таблица описателей названий и файлов статей ------')
    for n, a in enumerate(cfg['articles']):
        w('%sDB   %s,%s,%s,tend' % (_label('TxtDATA' if n == 0 else ''), _num(a['id']),
                                    _str(a['file'].ljust(NAME_LEN)), _str(a['title'])))
    w('TxtDLen EQU  $-TxtDATA')

    for win in cfg['window']:
        lab, items, opens = win['label'], win['items'], win.get('opens', [])
        width = win['width']
        title = _str(win['title'])
        if win.get('title_tab'):
            title = '%d,%s' % (win['title_tab'], title)
        w('')
        w(';------ Вектор окна "%s" ------' % win['title'])
        w('%sDB   %02d,%02d,%02d,%02d' % (_label(lab + 'WIN'), win['y'], win['x'],
                                         len(items) + 2, width))
        w('        DB   %s,%s' % (_bin(win['head_attr']), _bin(win['body_attr'])))
        w('        DB   #00,#00')
        w('        DW   %sOBJ' % lab)
        w('        DW   NotUsed')
        w('        DW   %sOPN' % lab)
        w('        DW   NotUsed')
        w('        DB   %s,tend' % title)
        w('%sLD   HL,%sMNU' % (_label(lab + 'OPN'), lab))
        w('        JP   PriMenu')
        w('%sDB   attr,%s' % (_label(lab + 'MNU'), _bin(st['text_attr'])))
        for it in items:
            w('        DB   %s,LF' % _str(it['text']))
        w('        DB   tend')
        for row, it in enumerate(items):
            if 'read' in it:
                kind, param, light = 1, ids[it['read']], st['read_attr']
            else:
                kind, param, light = 2 + opens.index(it['open']), 0, st['open_attr']
            w('%sDB   %02d,%s,%02d,00,01,%02d,%s,0' % (_label(lab + 'OBJ' if row == 0 else ''),
                                                    kind, _num(param), row, width - 2,
                                                    _bin(light)))
        w('        DB   tend')
        w('        DW   NotUsed')
        w('        DW   ReadTXT')
        for o in opens:
            w('        DW   Opn%s' % o)
        # openers: all but the last jump to one shared JP OpenWin
        for i, o in enumerate(opens):
            w('%sLD   IX,%sWIN' % (_label('Opn' + o), o))
            if i < len(opens) - 1:
                w('        JR   %sWJmp' % lab)
        if opens:
            w('%sJP   OpenWin' % _label(lab + 'WJmp' if len(opens) > 1 else ''))
    return '\r\n'.join(out) + '\r\n'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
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
