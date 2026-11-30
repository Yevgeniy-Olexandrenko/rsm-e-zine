"""Чтение архивов HRIP и распаковка блоков Hrust 2.

Порт процедур OpenHrp / DeHrip / DeHrust из sources/found/DeHripV1.H
(Dr.Lion/RSM). Формат описан в tools/FORMATS.md, раздел 3.
"""

SECTOR = 256
BLOCK_HEADER = 29
FLAG_STORED = 0x01   # блок хранится без сжатия
FLAG_LAST = 0x02     # последний блок файла


class HripError(Exception):
    pass


class _Bits:
    """Побитовое чтение потока Hrust 2: старший бит первым, байты по
    мере необходимости, вперемешку с байтами, читаемыми целиком."""

    def __init__(self, data, pos):
        self.data = data
        self.pos = pos
        self.c = 0x80

    def byte(self):
        b = self.data[self.pos]
        self.pos += 1
        return b

    def bit(self):
        # SLA C; JR NZ,$+6; LD C,(HL); INC HL; RL C
        carry = self.c >> 7
        self.c = (self.c << 1) & 0xFF
        if self.c == 0:
            b = self.byte()
            carry = b >> 7
            self.c = ((b << 1) | 1) & 0xFF
        return carry

    def bits_until_carry(self, a):
        """Сдвигает биты в A, пока из A не выйдет единица (RLA, JR NC)."""
        while True:
            carry = a >> 7
            a = ((a << 1) | self.bit()) & 0xFF
            if carry:
                return a


def dehrust2(packed, unpacked_len):
    """Распаковывает поток Hrust 2 (данные блока без 29-байтного заголовка).

    Первые 6 байт потока — последние 6 байт результата.
    """
    tail = packed[:6]
    src = _Bits(packed, 6)
    out = bytearray()

    def copy(offset, count):
        pos = len(out) + offset
        if pos < 0:
            raise HripError('ссылка за начало данных')
        for k in range(count):
            out.append(out[pos + k])

    out.append(src.byte())                        # DPC1: первый байт — литерал
    while True:
        if src.bit():                             # DPC0A
            out.append(src.byte())                # DPC1
            continue
        b = 1                                     # LD B,#01
        while True:                               # DPC4
            a = src.bits_until_carry(0x40)        # 2 бита
            if a < 3:
                a += b
                break
            b += 3
            if b == 0x10:
                a = b
                break
        if a == 4:                                # DPC5
            if not src.bit():
                n = src.bits_until_carry(0x10)    # 4 бита
                count = (n + 6) * 2               # DPC5A2: серия литералов
                for _ in range(count):
                    out.append(src.byte())
                continue
            a = src.byte()
            if a == 0:                            # DPC6: конец потока
                break
            if a < 0x10:
                length = a << 8 | src.byte()
                is_short = False
            else:
                length = a
                is_short = None
        else:
            length = a if a < 4 else a - 1        # ADC A,#FF
            is_short = None

        # DPC8: выбор формы смещения
        if length == 1:                           # DPC9: смещение -8..-1
            lo = src.bits_until_carry(0x3F)
            copy(lo - 256, 1)
            continue
        if length == 2 and is_short is None:      # DPC12: смещение -256..-1
            copy(src.byte() - 256, 2)
            continue
        if src.bit():                             # DPC12
            copy(src.byte() - 256, length)
            continue
        a = src.bits_until_carry(0x7F)            # 2 бита -> B
        b = a
        a = 0xFF
        while True:                               # DPC9B: старший байт
            a = (((a << 1) | src.bit()) - 1) & 0xFF
            b = (b + 1) & 0xFF
            if b == 0:
                break
        if a == 0xFF - 30:
            a = src.byte()
        hi = a
        lo = src.byte()
        copy(((hi << 8) | lo) - 0x10000, length)

    out += tail
    if len(out) != unpacked_len:
        raise HripError('распаковано %d байт, ожидалось %d' % (len(out), unpacked_len))
    return bytes(out)


class Block:
    def __init__(self, data, pos):
        if data[pos:pos + 5] != b'Hrst2':
            raise HripError('нет сигнатуры Hrst2 по смещению %d' % pos)
        h = data[pos:pos + BLOCK_HEADER]
        self.pos = pos
        self.flags = h[5]
        self.unpacked_len = h[6] | h[7] << 8
        self.packed_len = h[8] | h[9] << 8
        self.header_rest = h[10]                 # всегда #12 (18): длина остатка заголовка
        self.unknown = h[11:15]                  # 4 байта: не расшифрованы (CRC?)
        self.trdos = h[15:29]                    # TR-DOS заголовок файла, 14 байт
        self.packed = data[pos + BLOCK_HEADER:pos + BLOCK_HEADER + self.packed_len]

    @property
    def end(self):
        return self.pos + BLOCK_HEADER + self.packed_len

    def unpack(self):
        if self.flags & FLAG_STORED:
            if self.packed_len != self.unpacked_len:
                raise HripError('блок store: длины не совпадают')
            return bytes(self.packed)
        return dehrust2(self.packed, self.unpacked_len)


class Member:
    """Файл внутри архива: запись каталога + цепочка блоков."""

    def __init__(self, archive, index, rec):
        self.index = index
        self.rec = rec
        self.name = rec[0:8].decode('cp866').rstrip(' ')
        self.type = chr(rec[8])
        self.start = rec[9] | rec[10] << 8
        self.offset = (rec[11] | rec[12] << 8) * SECTOR + rec[13]
        self.read_sectors = rec[14]              # сколько секторов читать (упакованные данные)
        self.sectors = rec[15]                   # размер файла в секторах
        self.blocks = []
        pos = self.offset
        while True:
            blk = Block(archive.data, pos)
            self.blocks.append(blk)
            if blk.flags & FLAG_LAST:
                break
            pos = blk.end
        t = self.blocks[0].trdos
        if t[0:11] != rec[0:11]:
            raise HripError('имя в каталоге и в заголовке блока не совпадают: %r' % self.name)
        self.length = t[11] | t[12] << 8
        if t[13] != self.sectors:
            raise HripError('число секторов в каталоге и в блоке не совпадает: %r' % self.name)

    def unpack(self):
        return b''.join(b.unpack() for b in self.blocks)


class Archive:
    def __init__(self, data):
        if data[0:3] != b'HRi':
            raise HripError('нет сигнатуры HRi')
        self.data = data
        self.header = data[0:8]
        self.count = data[3]
        self.catalog_sector = data[5] | data[6] << 8
        cat = data[self.catalog_sector * SECTOR:]
        if cat[0:4] != b'Hrip':
            raise HripError('нет сигнатуры каталога Hrip')
        if cat[4] != self.count:
            raise HripError('число файлов в заголовке и каталоге не совпадает')
        self.catalog_header = cat[0:6]
        self.catalog_sectors = cat[5]
        self.members = [Member(self, i, cat[6 + i * 16:6 + (i + 1) * 16])
                        for i in range(self.count)]
