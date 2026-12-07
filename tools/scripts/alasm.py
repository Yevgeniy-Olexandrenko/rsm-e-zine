"""Tokenized ALASM sources (.H) -> text, for reading on PC.

    python tools/scripts/alasm.py file.H...

writes next to each file its text: name.utf8.txt (UTF-8, CRLF), as the
inAlasm plugin shows it. extract.py does the same for the .H files of the
image.

Format, as found in the sources of E_ZINE.TRD: a 64-byte header (name,
type "H", service fields), then lines: a length byte (counting itself) and
the line, a zero length byte ends the text. Trailing #FF bytes of a line
are filler; #FF at the start of a line means no indent. Labels, numbers,
expressions, strings and comments are text; a byte #01..#1F is that many
spaces; bytes from #80 are tokens: the first one in a line is a mnemonic
or directive (followed by a space), the next ones are registers and
conditions. The tables were derived from 23 sources of the developer's
disk and reproduce inAlasm's texts of them byte for byte (9528 lines).
"""

import sys

HEADER = 0x40

MNEMONIC = {
    0x80: 'INCLUDE', 0x81: 'INCBIN', 0x84: 'RLCA', 0x85: 'RRCA', 0x86: 'HALT', 0x87: 'CALL',
    0x88: 'PUSH', 0x8B: 'DJNZ', 0x8C: 'OUTI', 0x8E: 'LDIR', 0x8F: 'CPIR', 0x92: 'LDDR',
    0x93: 'CPDR', 0x97: 'DEFB', 0x98: 'DEFW', 0x99: 'DEFS', 0x9A: 'DISP', 0x9C: 'EDUP',
    0xA0: 'DISPLAY', 0xA1: 'EXA', 0xA2: 'DB', 0xA3: 'DW', 0xA4: 'DS', 0xA5: 'NOP',
    0xA6: 'INC', 0xA7: 'DEC', 0xA8: 'RLA', 0xA9: 'RRA', 0xAB: 'CPL', 0xAC: 'SCF',
    0xAE: 'ADD', 0xAF: 'ADC', 0xB0: 'SUB', 0xB1: 'SBC', 0xB2: 'AND', 0xB3: 'XOR',
    0xB4: 'RET', 0xB5: 'POP', 0xB7: 'EXX',
    0xB8: 'RLC',    # seen once (3BiT #2 mScrSave.H), confirmed by inAlasm
    0xB9: 'RRC', 0xBA: 'SLA', 0xBD: 'SRL',
    0xBE: 'BIT', 0xBF: 'RES', 0xC0: 'SET', 0xC1: 'OUT', 0xC2: 'NEG', 0xC5: 'LDI',
    0xC6: 'CPI', 0xC8: 'LDD', 0xCB: 'ORG', 0xCC: 'EQU', 0xCD: 'ENT', 0xCF: 'DUP',
    0xD4: 'LD', 0xD5: 'JR', 0xD6: 'JP', 0xD7: 'OR', 0xD8: 'CP', 0xD9: 'EX', 0xDA: 'DI',
    0xDB: 'EI', 0xDC: 'IN', 0xDD: 'RL', 0xDE: 'RR', 0xDF: 'IM',
}
OPERAND = {
    0x9F: '(BC)', 0xA0: '(DE)', 0xA1: '(HL)', 0xA2: '(SP)',
    0xA3: '(IX)',   # seen once (GSAYEm10.H), confirmed by inAlasm
    0xD0: '(C)', 0xD1: '(IX', 0xD2: '(IY',
    0xE0: 'BC', 0xE1: 'DE', 0xE2: 'HL', 0xE3: 'AF', 0xE4: 'IX', 0xE5: 'IY', 0xE6: 'SP',
    0xE7: 'NZ', 0xE8: 'NC',
    0xE9: 'PO',     # seen once (3BiT #2 RSMView3.H), confirmed by inAlasm
    0xEA: 'PE', 0xEB: 'HX', 0xEC: 'LX',
    0xEF: 'B', 0xF0: 'C', 0xF1: 'D', 0xF2: 'E', 0xF3: 'H', 0xF4: 'L', 0xF5: 'A',
    0xF6: 'P', 0xF7: 'M', 0xF8: 'Z', 0xF9: 'R', 0xFA: 'I',
}
READABLE_SUFFIX = '.utf8.txt'


def is_source(data):
    """Looks like a tokenized ALASM source: type "H" in the header."""
    return len(data) > HEADER and data[8:9] == b'H'


def line_text(raw):
    """One tokenized line (without the length byte) -> CP866 bytes."""
    raw = raw.rstrip(b'\xff')
    indent = raw[:1] != b'\xff'
    i = 0 if indent else 1
    start = i
    out = bytearray()
    first = True        # the next token is a mnemonic
    label = False       # text at the start of the line, before the mnemonic
    while i < len(raw):
        b = raw[i]
        if b == 0x3B:                               # comment: the rest as is
            out += raw[i:]
            break
        if b < 0x20:
            out += b' ' * b
            label = False
        elif b >= 0x80:
            table = MNEMONIC if first else OPERAND
            name = table.get(b)
            if name is None:
                name = '<#%02X>' % b
            if first:
                if label:
                    out += b' ' * max(1, 8 - len(out))
                elif not out and indent:
                    out += b' ' * 8
                out += name.encode() + b' '
                first = False
            else:
                out += name.encode()
            label = False
        elif b == 0x22:                             # string: as is
            j = raw.find(b'"', i + 1)
            j = len(raw) - 1 if j < 0 else j
            out += raw[i:j + 1]
            i = j
        else:
            if i == start and first:
                label = True
            out.append(b)
        i += 1
    return bytes(out)


def to_text(data):
    """Tokenized source -> text (UTF-8, CRLF)."""
    pos, lines = HEADER, []
    while pos < len(data) and data[pos]:
        n = data[pos]
        lines.append(line_text(data[pos + 1:pos + n]).decode('cp866'))
        pos += n
    return ''.join(line + '\r\n' for line in lines).encode('utf-8')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for path in sys.argv[1:]:
        with open(path, 'rb') as f:
            data = f.read()
        out = path.rsplit('.', 1)[0] + READABLE_SUFFIX if '.' in path else path + READABLE_SUFFIX
        with open(out, 'wb') as f:
            f.write(to_text(data))
        print('%s -> %s' % (path, out))


if __name__ == '__main__':
    main()
