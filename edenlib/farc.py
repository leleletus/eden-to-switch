"""FARC archives (FArC, compressed, and FArc, plain). The encrypted kind (FARC) isn't read."""
import gzip, os, struct, zlib

def read(path):
    """{name: bytes}"""
    b = open(path, 'rb').read(); kind = b[:4]; out = {}
    if kind not in (b'FArC', b'FArc'): raise ValueError(f'{path}: not a FARC this program reads ({kind!r})')
    end = struct.unpack_from('>I', b, 4)[0] + 8; o = 12
    while o < end:
        z = b.index(0, o); name = b[o:z].decode(); o = z + 1
        if kind == b'FArC':
            at, packed, size = struct.unpack_from('>3I', b, o); o += 12
            out[name] = zlib.decompressobj(31).decompress(b[at:at + packed])[:size] if packed != size else b[at:at + packed]
        else:
            at, size = struct.unpack_from('>2I', b, o); o += 8; out[name] = b[at:at + size]
    return out

def write_one(path, name, data):
    """a plain archive with one file"""
    n = name.encode() + b'\0'; head = 4 + len(n) + 8; at = (8 + head + 15) // 16 * 16
    out = b'FArc' + struct.pack('>II', head, 16) + n + struct.pack('>II', at, len(data))
    open(path, 'wb').write(out + b'\0' * (at - len(out)) + data)

def kind(path):
    with open(path, 'rb') as f: return f.read(4)

def write(path, files, kind=b'FArC'):
    """a whole archive, compressed (FArC) or plain (FArc), put in the place of what was there"""
    packed = {n: gzip.compress(d, 9, mtime=0) if kind == b'FArC' else d for n, d in files.items()}
    packed = {n: d if len(d) < len(files[n]) else files[n] for n, d in packed.items()} if kind == b'FArC' else packed
    head = 4 + sum(len(n.encode()) + 1 + (12 if kind == b'FArC' else 8) for n in files); at = (8 + head + 15) // 16 * 16; table = b''; body = b''; first = at
    for n, d in packed.items():
        table += n.encode() + b'\0' + (struct.pack('>3I', at, len(d), len(files[n])) if kind == b'FArC' else struct.pack('>2I', at, len(d)))
        body += d + b'\0' * (-len(d) % 16); at = first + len(body)
    out = kind + struct.pack('>II', head, 16) + table
    with open(path + '.new', 'wb') as f: f.write(out + b'\0' * (first - len(out)) + body)
    os.replace(path + '.new', path)
