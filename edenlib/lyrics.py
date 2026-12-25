"""The lines of lyrics the PC game's LyricsPatch.dll draws from its own files (lyrics_*/<id>_en2.toml, <id>_jp.toml), put where the Switch
game looks for them: orders in the songs' charts (.dsc) and the lines in the song list. Only for songs whose charts show none."""
import glob, os, re, struct
from . import pvdb
END, TIME, LYRIC = 0, 1, 24
# how many numbers follow each order of a chart
ARGS = (0, 1, 4, 2, 2, 2, 7, 4, 2, 6, 2, 1, 6, 2, 1, 1, 3, 2, 3, 5, 5, 4, 4, 5, 2, 0, 2, 4, 2, 2, 1, 21, 0, 3, 2, 5, 1, 1, 7, 1,
        1, 2, 1, 2, 1, 2, 3, 3, 1, 2, 2, 3, 6, 6, 1, 1, 2, 3, 1, 2, 2, 4, 4, 1, 2, 1, 2, 1, 1, 3, 3, 3, 2, 1, 9, 3, 2, 4, 2, 3,
        2, 24, 1, 2, 1, 3, 1, 3, 4, 1, 2, 6, 3, 2, 3, 3, 4, 1, 1, 3, 3, 4, 2, 3, 3, 8, 2)

def orders(b):
    """(time, order, its numbers) of a chart"""
    w = struct.unpack('<%di' % (len(b) // 4), b[:len(b) // 4 * 4]); i = 1; t = 0
    while i < len(w):
        o = w[i]
        if not 0 <= o < len(ARGS): raise ValueError(f'order {o} at {i}: not a chart of this game')
        a = w[i + 1:i + 1 + ARGS[o]]; i += 1 + ARGS[o]
        if o == TIME: t = a[0]
        yield t, o, a
        if o == END: return

def cues_of(path):
    """[(time, line)] of a .toml"""
    if not os.path.exists(path): return None
    r = [(round((int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])) * 1e5), re.sub(r'\\(.)', r'\1', m[4]).strip()) for m in
         re.finditer(r'time\s*=\s*(\d+):(\d+):([\d.]+)\s*,\s*text\s*=\s*"((?:\\.|[^"\\])*)"', open(path, encoding='utf-8').read())]
    return sorted(r, key=lambda x: x[0])

def with_cues(b, cues):
    """the chart with an order (time, line) for each cue among its own ones, which stay at their times"""
    n = len(b) // 4; w = struct.unpack(f'<{n}i', b[:n * 4]); out = [w[0]]; i = 1; t = k = 0
    def put(until, back):
        nonlocal k
        some = False
        while k < len(cues) and (until is None or cues[k][0] < until):
            out.extend((TIME, cues[k][0], LYRIC, cues[k][1], -1)); k += 1; some = True
        if some and back: out.extend((TIME, t))
    while i < n:
        o = w[i]; a = w[i + 1:i + 1 + ARGS[o]]
        if o == TIME: put(a[0], False); t = a[0]
        elif o == END: put(None, False); out.extend(w[i:]); break
        out.append(o); out.extend(a); i += 1 + ARGS[o]
    new = struct.pack(f'<{len(out)}i', *out) + b[n * 4:]
    rest = lambda x: [q for q in orders(x) if q[1] not in (TIME, LYRIC)]
    if rest(new) != rest(b) or [(t, a[0]) for t, o, a in orders(new) if o == LYRIC] != cues: raise ValueError('the chart would change')
    return new

def replace(path, data):
    """(never written through a link or into a file shared with the original)"""
    if os.path.lexists(path): os.remove(path)
    open(path, 'wb').write(data)

def add(packs, folder, say=print):
    """packs: the folder with the converted packs; folder: the one with the .toml"""
    songs = charts = 0
    for db in sorted(glob.glob(os.path.join(glob.escape(packs), '*', 'rom', 'mod_pv_db.txt'))):
        text = open(db, encoding='utf-8', errors='surrogateescape', newline='').read(); new = {}
        for i, s in sorted(pvdb.songs(text).items()):
            files = [p for x in pvdb.needs(s) if x.endswith('.dsc') for p in glob.glob(os.path.join(glob.escape(packs), '*', *x.split('/')))]
            if not files: continue
            data = {p: open(p, 'rb').read() for p in files}
            try: own = {p: [(t, a[0]) for t, o, a in orders(b) if o == LYRIC] for p, b in data.items()}
            except ValueError as e: say(f'  {i}: {e}; left as it is'); continue
            has = [p for p in files if own[p]]
            if has:   # (some difficulties have them and others not: those get the same ones)
                for p in files:
                    if not own[p]: replace(p, with_cues(data[p], own[has[0]])); charts += 1
                songs += len(has) < len(files); continue
            en, jp = cues_of(os.path.join(folder, f'{i}_en2.toml')), dict(cues_of(os.path.join(folder, f'{i}_jp.toml')) or [])
            if not en or not any(x for _, x in en): continue
            cues, lines = [], []
            for t, x in en:
                if x: lines.append((x, jp.get(t) or x)); cues.append((t, len(lines)))
                elif cues and cues[-1][1]: cues.append((t, 0))
            for p in files: replace(p, with_cues(data[p], cues)); charts += 1
            new[i] = lines; songs += 1
        if new: replace(db, _lines(text, new).encode('utf-8', 'surrogateescape'))
    return songs, charts

def _lines(text, new):
    nl = '\r\n' if '\r\n' in text else '\n'; out = []; done = set()
    rows = lambda pre, i: [f'{pre}.{k}.{q:03d}={x[c]}{nl}' for k, c in (('lyric', 1), ('lyric_en', 0)) for q, x in enumerate(new[i], 1)]
    for l in text.splitlines(True):
        m = re.match(r'\s*(pv_(\d+))\.lyric(_\w+)?\.\d+=', l); i = int(m[2]) if m else None
        if i not in new: out.append(l)
        elif i not in done: done.add(i); out += rows(m[1], i)
    for i in set(new) - done:   # (a song without lines: where the alphabet puts them, as the game looks for the keys so)
        own = [k for k, l in enumerate(out) if re.match(rf'\s*pv_0*{i}\.', l)]; pre = re.match(r'\s*(pv_\d+)', out[own[0]])[1]
        at = next((k for k in own if out[k].strip() > pre + '.lyric'), own[-1] + 1)
        if at and not out[at - 1].endswith('\n'): out[at - 1] += nl
        out[at:at] = rows(pre, i)
    return ''.join(out)

KINDS = ('romaji', 'english', 'japanese'); LISTS = ('*', 'rom', 'mod_pv_db.txt')
_same = lambda x: re.sub(r'[\W_]+', '', x).lower()

_EAST = re.compile('[\u1100-\u11ff\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]')

def _latin(song):
    """{number of a line: it} of a song that is not in Japanese and already has its original in Latin letters (English, Tagalog, Spanish...); None: another one"""
    r = {k: x for k, x in song['lyric'].items() if x}
    own = {k: x for k, x in r.items() if not _EAST.search(x)}
    return own if own and len(own) >= .9 * len(r) else None

def _romaji(song, folder, i):
    """{number of a line: it in Latin letters}, from Eden Project's own files (<id>.toml, at the same times as _jp and _en2); None: no such file"""
    text = dict(cues_of(os.path.join(folder, f'{i}.toml')) or []) if folder else {}
    if not any(text.values()): return None
    by = {}
    for end in ('_jp', '_en2'):
        for t, x in cues_of(os.path.join(folder, f'{i}{end}.toml')) or []:
            if _same(x) and text.get(t): by.setdefault(_same(x), text[t])
    r = {k: by.get(_same(song['lyric'].get(k, ''))) or by.get(_same(x)) for k, x in song['lyric_en'].items() if x}
    return {k: x for k, x in r.items() if x} if sum(map(bool, r.values())) >= .8 * len(r) else None

def written(text, kind, folder, numbers=None):
    """(the list with the lines of lyrics that a game in English shows (lyric_en) of another kind, the songs changed, those without it).
    numbers: {the song's number here: the one its files have}"""
    songs = {}
    for m in re.finditer(r'(?m)^\s*pv_(\d+)\.(lyric|lyric_en)\.(\d+)=([^\r\n]*)', text): songs.setdefault(int(m[1]), {'lyric': {}, 'lyric_en': {}})[m[2]][int(m[3])] = m[4].strip()
    if kind == 'english': return text, {i for i, s in songs.items() if any(s['lyric_en'].values())}, set()   # (as Eden Project has them)
    new = {i: {k: x for k, x in s['lyric'].items() if x} if kind == 'japanese' else _romaji(s, folder, (numbers or {}).get(i, i)) or _latin(s) for i, s in songs.items() if any(s['lyric_en'].values())}
    put = lambda m: m[1] + ((new.get(int(m[2])) or {}).get(int(m[3])) or m[4])
    return re.sub(r'(?m)^(\s*pv_(\d+)\.lyric_en\.(\d+)=)([^\r\n]*)', put, text), {i for i, x in new.items() if x}, {i for i, x in new.items() if not x}

def lists(packs):
    return sorted(glob.glob(os.path.join(glob.escape(packs), *LISTS)))

def write(packs, out, kind, folder, numbers=None):
    """each pack's list of songs with that kind of lyrics, to out/<pack>/rom/ (which may be packs itself). (songs changed, songs left in English)"""
    good, bad = set(), set()
    for p in lists(packs):
        text, a, b = written(open(p, encoding='utf-8', errors='surrogateescape', newline='').read(), kind, folder, numbers); good |= a; bad |= b
        q = os.path.join(out, os.path.relpath(p, packs))
        if a: os.makedirs(os.path.dirname(q), exist_ok=True); replace(q, text.encode('utf-8', 'surrogateescape'))
    return good, bad - good
