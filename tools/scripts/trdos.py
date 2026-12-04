"""Reading and building TR-DOS (TRD) disk images; host file naming rules.

The format is described in tools/FORMATS.md, section 1.
"""

SECTOR = 256
TRACK_SECTORS = 16
MAX_PART = 65280          # longest TR-DOS file (255 sectors)
SYS_OFFSET = 0x800        # system sector (track 0, sector 8)
DATA_START = 16           # first logical data sector
DISK_TYPES = {0x16: 80 * 2 * TRACK_SECTORS}   # 80 tracks, 2 sides
TRDOS_ID = 0x10

# Characters not allowed in Windows file names; escaped as #XX.
_FORBIDDEN = set('<>:"/\\|?*')
_EXT_CHARS = set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')


def decode_name(raw):
    """8-byte TR-DOS name -> string (CP866) without trailing spaces."""
    return raw.decode('cp866').rstrip(' ')


def encode_name(name):
    """String -> 8-byte TR-DOS name padded with spaces."""
    raw = name.encode('cp866')
    if len(raw) > 8:
        raise ValueError('name longer than 8 characters: %r' % name)
    return raw.ljust(8, b' ')


def extension(ftype, start):
    """Host file name extension.

    The TR-DOS type is one character. If the file is not BASIC and both
    START bytes are letters/digits, they are the 2nd and 3rd characters
    of the extension (txt, hrp, scr). Spaces mean a 1-character extension.
    """
    ext = ftype
    if ftype != 'B':
        tail = bytes([start & 0xFF, start >> 8]).decode('latin-1').rstrip(' ')
        if tail and all(c in _EXT_CHARS for c in tail):
            ext += tail
    return ext


def host_escape(text, whole=True):
    """Escapes only what Windows forbids in file names.

    whole=True: text is a complete file or folder name, so a trailing
    dot or space is escaped too.
    """
    out = []
    for ch in text:
        if ch in _FORBIDDEN or ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append('#%02X' % ord(ch))
        else:
            out.append(ch)
    s = ''.join(out)
    while whole and s and s[-1] in '. ':
        s = s[:-1] + '#%02X' % ord(s[-1])
    return s


def host_name(name, ftype, start):
    stem = host_escape(name, whole=False) or '#20'
    return host_escape('%s.%s' % (stem, extension(ftype, start)))


def content_size(ftype, length, sectors, data):
    """How many bytes of the occupied sectors are the file content.

    Code files: LENGTH, if it agrees with the sector count.
    BASIC: program + autostart tail (#80 #AA + 2-byte line number).
    If there are more sectors than LENGTH needs (BASIC with appended
    code, or an unreliable LENGTH), the content is all the sectors.
    The rest of the last sector (slack) is garbage, not part of the file.
    """
    size = length
    if ftype == 'B' and data[length:length + 2] == b'\x80\xAA':
        size = length + 4
    if (size + SECTOR - 1) // SECTOR == sectors:
        return size
    return sectors * SECTOR


class Entry:
    """TR-DOS catalog entry."""

    def __init__(self, index, raw):
        self.index = index
        self.raw = raw
        self.name = decode_name(raw[0:8])
        self.type = chr(raw[8])
        self.start = raw[9] | raw[10] << 8
        self.length = raw[11] | raw[12] << 8
        self.sectors = raw[13]
        self.sector = raw[14]
        self.track = raw[15]

    @property
    def lsn(self):
        """Logical number of the first sector."""
        return self.track * TRACK_SECTORS + self.sector

    @property
    def deleted(self):
        return self.raw[0] == 1


class Image:
    def __init__(self, data):
        self.data = data
        sysb = data[SYS_OFFSET:SYS_OFFSET + SECTOR]
        if sysb[0xE7] != TRDOS_ID:
            raise ValueError('no TR-DOS id (#10 at #8E7)')
        self.first_free_sector = sysb[0xE1]
        self.first_free_track = sysb[0xE2]
        self.disk_type = sysb[0xE3]
        self.file_count = sysb[0xE4]
        self.free_sectors = sysb[0xE5] | sysb[0xE6] << 8
        self.deleted_count = sysb[0xF4]
        self.label = sysb[0xF5:0xFD].decode('cp866')
        self.entries = []
        for i in range(128):
            raw = data[i * 16:(i + 1) * 16]
            if raw[0] == 0:
                break
            self.entries.append(Entry(i, raw))

    @classmethod
    def load(cls, path):
        with open(path, 'rb') as f:
            return cls(f.read())

    def sectors_of(self, entry):
        off = entry.lsn * SECTOR
        return self.data[off:off + entry.sectors * SECTOR]

    def logical_files(self):
        """Groups catalog entries into logical files.

        A big file (> 65280 bytes) is stored in parts: same name and
        START, all parts but the last are 65280 bytes, the type of the
        2nd and following parts is '0', '1', '2'...
        Returns a list of entry lists.
        """
        groups = []
        ents = self.entries
        i = 0
        while i < len(ents):
            group = [ents[i]]
            j = i + 1
            while (j < len(ents) and ents[j - 1].length == MAX_PART
                   and ents[j].name == ents[i].name
                   and ents[j].start == ents[i].start
                   and ents[j].type == str(j - i - 1)):
                group.append(ents[j])
                j += 1
            groups.append(group)
            i = j
        return groups

    def content(self, group):
        """Content of a logical file (entry group) without slack."""
        data = b''.join(self.sectors_of(e) for e in group)
        last = group[-1]
        size = MAX_PART * (len(group) - 1) + content_size(
            last.type, last.length, last.sectors, self.sectors_of(last))
        return data[:size]


class DiskFile:
    """Logical file to write to the disk.

    data is the content without slack; on disk it is padded with zeros
    to `sectors` sectors. A file over 65280 bytes is written in parts
    (see logical_files).
    """

    def __init__(self, name, ftype, start, length, sectors, data):
        if len(data) > sectors * SECTOR:
            raise ValueError('%s: content does not fit in %d sectors' % (name, sectors))
        self.name = name
        self.type = ftype
        self.start = start
        self.length = length
        self.sectors = sectors
        self.data = data

    def entries(self):
        """File parts: (type, LENGTH, sectors, data)."""
        body = self.data.ljust(self.sectors * SECTOR, b'\0')
        if self.sectors <= 255:
            return [(self.type, self.length, self.sectors, body)]
        if self.length != len(self.data):
            raise ValueError('%s: LENGTH of a big file must equal its size' % self.name)
        parts = []
        for n, pos in enumerate(range(0, self.length, MAX_PART)):
            chunk = self.data[pos:pos + MAX_PART]
            count = (len(chunk) + SECTOR - 1) // SECTOR
            ftype = self.type if n == 0 else str(n - 1)
            parts.append((ftype, len(chunk), count, chunk.ljust(count * SECTOR, b'\0')))
        if sum(p[2] for p in parts) != self.sectors:
            raise ValueError('%s: part sector counts do not add up' % self.name)
        return parts


def build_image(files, label, disk_type=0x16):
    """Builds a TRD image: files back to back from sector 16, zeros elsewhere."""
    total = DISK_TYPES.get(disk_type)
    if total is None:
        raise ValueError('disk type #%02X is not supported' % disk_type)
    image = bytearray(total * SECTOR)
    lsn = DATA_START
    count = 0
    for f in files:
        for ftype, length, sectors, body in f.entries():
            if count == 128:
                raise ValueError('more than 128 catalog entries')
            if lsn + sectors > total:
                raise ValueError('files do not fit on the disk')
            image[count * 16:(count + 1) * 16] = encode_name(f.name) + bytes([
                ord(ftype), f.start & 0xFF, f.start >> 8,
                length & 0xFF, length >> 8, sectors,
                lsn % TRACK_SECTORS, lsn // TRACK_SECTORS])
            image[lsn * SECTOR:lsn * SECTOR + len(body)] = body
            lsn += sectors
            count += 1
    sysb = bytearray(SECTOR)
    sysb[0xE1] = lsn % TRACK_SECTORS
    sysb[0xE2] = lsn // TRACK_SECTORS
    sysb[0xE3] = disk_type
    sysb[0xE4] = count
    free = total - lsn
    sysb[0xE5] = free & 0xFF
    sysb[0xE6] = free >> 8
    sysb[0xE7] = TRDOS_ID
    sysb[0xF5:0x100] = encode_name(label) + b'   '   # label: 8 bytes + 3 spaces
    image[SYS_OFFSET:SYS_OFFSET + SECTOR] = sysb
    return bytes(image)
