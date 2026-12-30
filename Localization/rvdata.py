"""Read the VX Ace data used here; patch only Marshal string payloads."""
from pathlib import Path
import re
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / ".local" / "original" / "Data"


class String(str):
    def __new__(cls, raw, pos, end):
        obj = super().__new__(cls, raw.decode('utf-8', 'surrogateescape'))
        obj.raw = raw
        obj.pos = pos
        obj.end = end
        return obj


class Record(dict):
    def __init__(self, typename):
        self.typename = typename


def packed(n):
    if n == 0:
        return b'\x00'
    if n < 123:
        return bytes([n + 5])
    count = (n.bit_length() + 7) // 8
    return bytes([count]) + n.to_bytes(count, 'little')


class File:
    def __init__(self, data):
        self.data = data
        self.i = 2
        self.objects = []
        self.symbols = []
        self.changes = {}
        if data[:2] != b'\x04\x08':
            raise ValueError('Not a Ruby Marshal 4.8 file')
        self.root = self.read()
        if self.i != len(self.data):
            raise ValueError('Trailing bytes')

    def byte(self):
        self.i += 1
        return self.data[self.i-1]

    def number(self):
        c = self.byte()
        if c > 127:
            c -= 256
        if c == 0:
            return 0
        if abs(c) > 4:
            return c - 5 if c > 0 else c + 5
        self.i += abs(c)
        v = int.from_bytes(self.data[self.i-abs(c):self.i], 'little')
        return v if c > 0 else v - (1 << (-8*c))

    def blob(self):
        size = self.number()
        self.i += size
        return self.data[self.i-size:self.i]

    def keep(self, obj):
        self.objects.append(obj)
        return obj

    def pairs(self, obj):
        for _ in range(self.number()):
            key = self.read()
            val = self.read()
            if obj is not None:
                obj[key] = val
        return obj

    def read(self):
        t = chr(self.byte())
        if t == 'i':
            return self.number()
        if t == '0':
            return None
        if t in 'TF':
            return t == 'T'
        if t == ':':
            self.symbols.append(self.blob().decode('utf8'))
            return self.symbols[-1]
        if t == ';':
            return self.symbols[self.number()]
        if t == '@':
            return self.objects[self.number()]
        if t == 'I':
            obj = self.read()
            self.pairs(None)
            return obj
        if t == '"':
            pos = self.i
            return self.keep(String(self.blob(), pos, self.i))
        if t == '[':
            items = self.keep([])
            for _ in range(self.number()):
                items.append(self.read())
            return items
        if t == '{':
            return self.pairs(self.keep({}))
        if t == 'o':
            return self.pairs(self.keep(Record(self.read())))
        if t == 'u':
            return self.keep((self.read(), self.blob()))
        if t == 'f':
            return self.keep(float(self.blob().split(b'\0', 1)[0]))
        if t == 'l':
            sign = self.byte()
            size = self.number() * 2
            self.i += size
            val = int.from_bytes(self.data[self.i-size:self.i], 'little')
            return self.keep(-val if sign == 45 else val)
        raise ValueError(f'Unhandled type {t!r} at {self.i-1}')

    def set(self, old, val):
        raw = val if isinstance(val, bytes) else val.encode('utf8')
        if old.pos in self.changes:
            if self.changes[old.pos][1] != raw:
                raise ValueError(f'Conflicting translations of {old!r}')
        elif raw != old.raw:
            self.changes[old.pos] = (old.end, raw)

    def render(self):
        result = bytearray()
        i = 0
        for pos, (end, raw) in sorted(self.changes.items()):
            result.extend(self.data[i:pos])
            result.extend(packed(len(raw)))
            result.extend(raw)
            i = end
        result.extend(self.data[i:])
        return result

    def records(self, typename):
        return (o for o in self.objects if isinstance(o, Record) and o.typename == typename)


def files(base=SOURCE):
    for p in sorted(base.glob('*.rvdata2')):
        if not p.stem.startswith('Save'):
            yield p.stem, File(p.read_bytes())


def scripts(f):
    for i, (_, name, blob) in enumerate(f.root):
        yield i, name, blob, zlib.decompress(blob.raw).decode('utf-8')
