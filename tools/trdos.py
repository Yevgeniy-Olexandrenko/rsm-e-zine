"""Чтение образов TR-DOS (TRD) и правила именования файлов.

Формат описан в tools/FORMATS.md, раздел 1.
"""

SECTOR = 256
TRACK_SECTORS = 16
MAX_PART = 65280          # максимальная длина файла TR-DOS (255 секторов)
SYS_OFFSET = 0x800        # системный сектор (дорожка 0, сектор 8)
DATA_START = 16           # первый логический сектор данных

# Символы, недопустимые в именах файлов Windows; экранируются как #XX.
_FORBIDDEN = set('<>:"/\\|?*')
_EXT_CHARS = set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')


def decode_name(raw):
    """8 байт имени TR-DOS -> строка (CP866) без концевых пробелов."""
    return raw.decode('cp866').rstrip(' ')


def encode_name(name):
    """Строка -> 8 байт имени TR-DOS, дополненные пробелами."""
    raw = name.encode('cp866')
    if len(raw) > 8:
        raise ValueError('имя длиннее 8 символов: %r' % name)
    return raw.ljust(8, b' ')


def extension(ftype, start):
    """Расширение для имени на диске PC.

    Тип TR-DOS — один символ. Если файл не BASIC и оба байта START —
    буквы/цифры, то это 2-й и 3-й символы расширения (txt, hrp, scr).
    Пробелы в START означают, что расширение односимвольное.
    """
    ext = ftype
    if ftype != 'B':
        tail = bytes([start & 0xFF, start >> 8]).decode('latin-1').rstrip(' ')
        if tail and all(c in _EXT_CHARS for c in tail):
            ext += tail
    return ext


def host_escape(text, whole=True):
    """Экранирует только то, что запрещено в именах Windows.

    whole=True — text является полным именем файла или папки: тогда
    экранируется и точка/пробел в конце (Windows их не допускает).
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
    """Сколько байт из занятых секторов считать содержимым файла.

    Кодовые файлы: LENGTH, если она согласуется с числом секторов.
    BASIC: программа + хвост автозапуска (#80 #AA + 2 байта строки).
    Если секторов больше, чем нужно по LENGTH (BASIC с «прицепом»
    кода или недостоверная LENGTH), содержимое — все сектора целиком.
    Остаток последнего сектора (slack) — мусор, не часть файла.
    """
    size = length
    if ftype == 'B' and data[length:length + 2] == b'\x80\xAA':
        size = length + 4
    if (size + SECTOR - 1) // SECTOR == sectors:
        return size
    return sectors * SECTOR


class Entry:
    """Запись каталога TR-DOS."""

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
        """Логический номер первого сектора."""
        return self.track * TRACK_SECTORS + self.sector

    @property
    def deleted(self):
        return self.raw[0] == 1


class Image:
    def __init__(self, data):
        self.data = data
        sysb = data[SYS_OFFSET:SYS_OFFSET + SECTOR]
        if sysb[0xE7] != 0x10:
            raise ValueError('нет идентификатора TR-DOS (#10 по адресу #8E7)')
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
        """Группирует записи каталога в логические файлы.

        Большой файл (> 65280 байт) хранится частями: одинаковые имя и
        START, все части кроме последней по 65280 байт, первый символ
        типа у 2-й и следующих частей — '0', '1', '2'...
        Возвращает список списков записей.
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
