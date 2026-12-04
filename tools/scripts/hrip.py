"""Reading and building HRIP archives, unpacking Hrust 2 blocks.

Reading is a port of OpenHrp / DeHrip / DeHrust from
sources/found/DeHripV1.H (Dr.Lion/RSM). Building follows the HRiP 1.05
archiver; compression is done by an external packer (tools/hrust/hrust.exe).
The format is described in tools/FORMATS.md, section 3.
"""

import trdos

SECTOR = 256
BLOCK_HEADER = 29
BLOCK_SIZE = 16384   # HRiP splits files into 16 KB blocks
EXTRA_INFO = 18      # DOPINFO: 2 CRC16 + 14-byte TR-DOS header
FLAG_STORED = 0x01   # block stored uncompressed
FLAG_LAST = 0x02     # last block of the file
FLAG_END = 0x04      # block of the last file in the archive


class HripError(Exception):
    pass


class _Bits:
    """Bit reader for a Hrust 2 stream: MSB first, flag bytes fetched on
    demand, interleaved with whole bytes."""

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
        """Shifts bits into A until a 1 comes out of A (RLA, JR NC)."""
        while True:
            carry = a >> 7
            a = ((a << 1) | self.bit()) & 0xFF
            if carry:
                return a


def dehrust2(packed, unpacked_len):
    """Unpacks a Hrust 2 stream (block data without the 29-byte header).

    The first 6 bytes of the stream are the last 6 bytes of the result.
    """
    tail = packed[:6]
    src = _Bits(packed, 6)
    out = bytearray()

    def copy(offset, count):
        pos = len(out) + offset
        if pos < 0:
            raise HripError('reference before the start of data')
        for k in range(count):
            out.append(out[pos + k])

    out.append(src.byte())                        # DPC1: first byte is a literal
    while True:
        if src.bit():                             # DPC0A
            out.append(src.byte())                # DPC1
            continue
        b = 1                                     # LD B,#01
        while True:                               # DPC4
            a = src.bits_until_carry(0x40)        # 2 bits
            if a < 3:
                a += b
                break
            b += 3
            if b == 0x10:
                a = b
                break
        if a == 4:                                # DPC5
            if not src.bit():
                n = src.bits_until_carry(0x10)    # 4 bits
                count = (n + 6) * 2               # DPC5A2: literal run
                for _ in range(count):
                    out.append(src.byte())
                continue
            a = src.byte()
            if a == 0:                            # DPC6: end of stream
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

        # DPC8: offset form
        if length == 1:                           # DPC9: offset -8..-1
            lo = src.bits_until_carry(0x3F)
            copy(lo - 256, 1)
            continue
        if length == 2 and is_short is None:      # DPC12: offset -256..-1
            copy(src.byte() - 256, 2)
            continue
        if src.bit():                             # DPC12
            copy(src.byte() - 256, length)
            continue
        a = src.bits_until_carry(0x7F)            # 2 bits -> B
        b = a
        a = 0xFF
        while True:                               # DPC9B: high byte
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
        raise HripError('unpacked %d bytes, expected %d' % (len(out), unpacked_len))
    return bytes(out)


class Block:
    def __init__(self, data, pos):
        if data[pos:pos + 5] != b'Hrst2':
            raise HripError('no Hrst2 signature at offset %d' % pos)
        h = data[pos:pos + BLOCK_HEADER]
        self.pos = pos
        self.flags = h[5]
        self.unpacked_len = h[6] | h[7] << 8
        self.packed_len = h[8] | h[9] << 8
        self.extra_info = h[10]                  # DOPINFO, always 18 here
        self.crc_packed = h[11] | h[12] << 8     # CRC16 of packed data (of source if stored)
        self.crc_unpacked = h[13] | h[14] << 8   # CRC16 of source data
        self.trdos = h[15:29]                    # TR-DOS file header, 14 bytes
        self.packed = data[pos + BLOCK_HEADER:pos + BLOCK_HEADER + self.packed_len]

    @property
    def end(self):
        return self.pos + BLOCK_HEADER + self.packed_len

    def unpack(self):
        if self.flags & FLAG_STORED:
            if self.packed_len != self.unpacked_len:
                raise HripError('stored block: lengths differ')
            return bytes(self.packed)
        return dehrust2(self.packed, self.unpacked_len)


class Member:
    """File in an archive: catalog record + chain of blocks."""

    def __init__(self, archive, index, rec):
        self.index = index
        self.rec = rec
        self.name = rec[0:8].decode('cp866').rstrip(' ')
        self.type = chr(rec[8])
        self.start = rec[9] | rec[10] << 8
        self.offset = (rec[11] | rec[12] << 8) * SECTOR + rec[13]
        self.read_sectors = rec[14]              # sectors of packed data
        self.sectors = rec[15]                   # file size in sectors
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
            raise HripError('name in catalog and block header differ: %r' % self.name)
        self.length = t[11] | t[12] << 8
        if t[13] != self.sectors:
            raise HripError('sector count in catalog and block differ: %r' % self.name)

    def unpack(self):
        return b''.join(b.unpack() for b in self.blocks)


class Archive:
    def __init__(self, data):
        if data[0:3] != b'HRi':
            raise HripError('no HRi signature')
        self.data = data
        self.header = data[0:8]
        self.count = data[3]
        self.catalog_sector = data[5] | data[6] << 8
        cat = data[self.catalog_sector * SECTOR:]
        if cat[0:4] != b'Hrip':
            raise HripError('no Hrip catalog signature')
        if cat[4] != self.count:
            raise HripError('file count in header and catalog differ')
        self.catalog_header = cat[0:6]
        self.catalog_sectors = cat[5]
        self.members = [Member(self, i, cat[6 + i * 16:6 + (i + 1) * 16])
                        for i in range(self.count)]


def crc16(data):
    """Hrust Library CRC16: polynomial #1021, initial 0, MSB first."""
    crc = 0
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else crc << 1
        crc &= 0xFFFF
    return crc


class SourceFile:
    """File to pack: TR-DOS attributes and data in whole sectors."""

    def __init__(self, name, ftype, start, length, data):
        if len(data) % SECTOR or not 0 < len(data) <= 255 * SECTOR:
            raise HripError('%s: length %d is not 1..255 whole sectors' % (name, len(data)))
        self.name = name
        self.type = ftype
        self.start = start
        self.length = length
        self.data = data

    @property
    def sectors(self):
        return len(self.data) // SECTOR

    def trdos_header(self):
        """Name, type and START (11 bytes) and the full TR-DOS header (14 bytes)."""
        head = trdos.encode_name(self.name) + self.type.encode('latin-1') + bytes(
            [self.start & 0xFF, self.start >> 8])
        return head, head + bytes([self.length & 0xFF, self.length >> 8, self.sectors])


def build(files, pack, gap=None):
    """Builds an HRIP archive with a catalog, as HRiP 1.05 does.

    files: SourceFile list in archive order; pack(data) -> (stream, stored)
    packs one block; gap: bytes between the blocks and the catalog
    (None = zeros). Returns the archive and the block parameters of each
    file (as in the manifest).
    """
    out = bytearray(8)
    catalog = bytearray()
    blocks_info = []
    for i, f in enumerate(files):
        head11, head14 = f.trdos_header()
        offset = len(out)
        info = []
        for pos in range(0, len(f.data), BLOCK_SIZE):
            chunk = f.data[pos:pos + BLOCK_SIZE]
            stream, stored = pack(chunk)
            flags = FLAG_STORED if stored else 0
            if pos + BLOCK_SIZE >= len(f.data):
                flags |= FLAG_LAST
            if i == len(files) - 1:
                flags |= FLAG_END
            crc_unpacked = crc16(chunk)
            crc_packed = crc_unpacked if stored else crc16(stream)
            out += b'Hrst2' + bytes([
                flags,
                len(chunk) & 0xFF, len(chunk) >> 8,
                len(stream) & 0xFF, len(stream) >> 8,
                EXTRA_INFO,
                crc_packed & 0xFF, crc_packed >> 8,
                crc_unpacked & 0xFF, crc_unpacked >> 8]) + head14 + stream
            info.append({'flags': flags, 'unpacked': len(chunk), 'packed': len(stream),
                         'crc_packed': crc_packed, 'crc_unpacked': crc_unpacked})
        blocks_info.append(info)
        # each block with its header is rounded up to sectors separately
        read = sum((BLOCK_HEADER + b['packed'] + SECTOR - 1) // SECTOR for b in info)
        if read > 255:
            raise HripError('%s: packed data longer than 255 sectors' % f.name)
        catalog += head11 + bytes([
            (offset // SECTOR) & 0xFF, offset // SECTOR >> 8,
            offset % SECTOR, read, f.sectors])

    # end of blocks = LAST*256 - (256 - SMESH); the catalog starts at sector LAST
    end = len(out)
    last = (end + SECTOR - 1) // SECTOR
    smesh = end - (last - 1) * SECTOR
    if smesh == SECTOR:
        raise HripError('blocks end on a sector boundary: SMESH is unknown for this case')
    pad = last * SECTOR - end
    if gap is None:
        gap = bytes(pad)
    elif len(gap) != pad:
        raise HripError('gap before catalog: %d bytes, expected %d' % (len(gap), pad))
    out += gap
    out[0:8] = b'HRi' + bytes([len(files), smesh, last & 0xFF, last >> 8, 1])

    cat = b'Hrip' + bytes([len(files)]) + b'\0' + catalog
    cat_sectors = (len(cat) + SECTOR - 1) // SECTOR
    cat = bytearray(cat.ljust(cat_sectors * SECTOR, b'\0'))
    cat[5] = cat_sectors
    out += cat
    return bytes(out), blocks_info
