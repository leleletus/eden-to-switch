"""A CRI USM movie as a Matroska file with the very same VP9 pictures (nothing is encoded again). The Switch game plays Matroska, under
the .mp4 name its song list gives. Nothing else is needed for VP9; an H.264 movie needs ffmpeg."""
import os, shutil, struct, subprocess, tempfile

def video(path):
    """(stream, pictures a second)"""
    b = open(path, 'rb').read()
    if b[:4] != b'CRID': raise ValueError('not a USM movie')
    i, out, fps = 0, [], 0
    while i + 32 <= len(b):
        tag, size = b[i:i + 4], struct.unpack_from('>I', b, i + 4)[0]
        if tag == b'@SFV' and b[i + 15] & 3 == 0:
            pad = struct.unpack_from('>H', b, i + 10)[0]
            out.append(b[i + 8 + b[i + 9]:i + 8 + size - pad]); fps = fps or struct.unpack_from('>I', b, i + 20)[0] / 100
        i += 8 + size
    if not out: raise ValueError('no video in it')
    return b''.join(out), fps

def frames(ivf):
    """(width, height, [(milliseconds, picture)], length of one picture in ns)"""
    head, w, h, rate, scale = struct.unpack_from('<H4x2H2I', ivf, 6); o = head; r = []
    while o + 12 <= len(ivf):
        n, pts = struct.unpack_from('<IQ', ivf, o); r.append(((2000 * pts * scale + rate) // (2 * rate), ivf[o + 12:o + 12 + n])); o += 12 + n
    return w, h, r, round(1e9 * scale / rate)

def is_key(f):
    """whether a VP9 picture stands by itself: marker (2 bits), profile (2, and a spare one for profile 3), shows another one, kind"""
    b = f[0]; k = 4 + ((b >> 4) & 3 == 3)
    return not (b >> (7 - k)) & 1 and not (b >> (6 - k)) & 1

def _el(ident, data):
    n = len(data); w = next(k for k in range(1, 9) if n < (1 << 7 * k) - 1)
    return bytes.fromhex(ident) + ((1 << 7 * w) | n).to_bytes(w, 'big') + data
_uint = lambda ident, v: _el(ident, v.to_bytes(max(1, (v.bit_length() + 7) // 8), 'big'))
_text = lambda ident, s: _el(ident, s.encode())

def matroska(w, h, pics, each, path):
    ebml = _el('1a45dfa3', _uint('4286', 1) + _uint('42f7', 1) + _uint('42f2', 4) + _uint('42f3', 8) + _text('4282', 'matroska') + _uint('4287', 4) + _uint('4285', 2))
    info = _el('1549a966', _uint('2ad7b1', 1000000) + _text('4d80', 'eden-to-switch') + _text('5741', 'eden-to-switch') +
               _el('4489', struct.pack('>d', pics[-1][0] + each / 1e6)))
    tracks = _el('1654ae6b', _el('ae', _uint('d7', 1) + _uint('73c5', 1) + _uint('9c', 0) + _text('22b59c', 'und') + _text('86', 'V_VP9') + _uint('83', 1) +
                                 _uint('23e383', each) + _el('e0', _uint('b0', w) + _uint('ba', h) + _uint('9a', 2))))
    clusters, cues, body, start, size = [], [], b'', None, 0
    def close():
        nonlocal size
        if body: c = _el('1f43b675', _uint('e7', start) + body); clusters.append(c); size += len(c)
    blocks = []
    for t, f in pics:
        key = is_key(f)
        if start is None or key or t - start > 5000 or sum(map(len, blocks)) > 5 << 20:
            body = b''.join(blocks); close(); blocks = []; start = t
            if key: cues.append((t, size))
        blocks.append(_el('a3', b'\x81' + struct.pack('>hB', t - start, 0x80 if key else 0) + f))
    body = b''.join(blocks); close()
    SEEK = 160   # (room for the table of contents)
    first = SEEK + len(info) + len(tracks)
    index = _el('1c53bb6b', b''.join(_el('bb', _uint('b3', t) + _el('b7', _uint('f7', 1) + _uint('f1', first + at))) for t, at in cues))
    seek = _el('114d9b74', b''.join(_el('4dbb', _el('53ab', bytes.fromhex(i)) + _uint('53ac', at)) for i, at in
                                    (('1549a966', SEEK), ('1654ae6b', SEEK + len(info)), ('1c53bb6b', first + size))))
    void = SEEK - len(seek) - 9; seek += b'\xec' + (1 << 56 | void).to_bytes(8, 'big') + b'\0' * void
    total = first + size + len(index)
    with open(path, 'wb') as o:
        o.write(ebml + bytes.fromhex('18538067') + (1 << 56 | total).to_bytes(8, 'big') + seek + info + tracks)
        for c in clusters: o.write(c)
        o.write(index)

def convert(src, dst):
    data, fps = video(src); tmp = dst + '.part'
    if data[:4] == b'DKIF' and data[8:12] == b'VP90': matroska(*frames(data), tmp)
    elif data[:3] == b'\0\0\1' or data[:4] == b'\0\0\0\1':
        if not shutil.which('ffmpeg'): raise ValueError('this one is H.264: ffmpeg is needed')
        with tempfile.TemporaryDirectory() as d:
            raw = os.path.join(d, 'v.h264'); open(raw, 'wb').write(data)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'h264', '-r', f'{fps:g}', '-i', raw, '-map', '0:v', '-c', 'copy', '-f', 'matroska', tmp], check=True)
    else: raise ValueError('unknown kind of video in it')
    os.replace(tmp, dst)
