"""Songs whose number the Switch game keeps for something else. 700 and 701 are its two tutorials (Rhythm Game's and Mix Mode's), which the PC
game doesn't have: Eden Project's "Melt -F2nd edition-" is 701, so Mix Mode's tutorial played Melt, and the list hid it. Such a song gets
another number everywhere: in its files' names, in the lists, and in the names inside them (all of the same length, so nothing else moves)."""
import os, re
from . import farc, packs, pvdb
from .lang import L

TUTORIALS = (700, 701)
# in none of the game's files or its DLC's, nor in Eden Project's
FREE = (696, 695, 694, 693, 692, 691)
LISTS = re.compile(r'(?i)(^|/)mod_[^/]*\.(bin|txt|farc)$')   # (a pack's own; its whole copies of the game's lists name the tutorials)

def _changed(data, old, new):
    data = re.sub(rb'(?i)(pv_?|PVTMB_|SONG_(?:BG|JK|LOGO))%d(?!\d)' % old, lambda m: m[1] + b'%d' % new, data)   # (its pictures in the list too)
    return re.sub(rb'(?m)^(pv_%d\.disp2d\.set_name=)%d(?=\r?$)' % (new, old), lambda m: m[1] + b'%d' % new, data)

def _name(rel, old, new):
    rel = re.sub(rf'(?i)(pv_?){old}(?!\d)', lambda m: f'{m[1]}{new}', rel)
    return re.sub(rf'(?i)(^|/)(lyrics[^/]*/){old}(?=[_.])', lambda m: f'{m[1]}{m[2]}{new}', rel)

def _write(path, data):   # (a new file in its place: the old one may be another name of the PC's)
    with open(path + '.new', 'wb') as f: f.write(data)
    os.replace(path + '.new', path)

def songs_of(folder):
    """{number: {title: (pack, title in English)}}, by the lists of all the packs"""
    r = {}
    for name in sorted(os.listdir(folder)):
        p = os.path.join(folder, name, 'rom', 'mod_pv_db.txt')
        if os.path.isfile(p):
            for i, s in pvdb.songs(open(p, encoding='utf-8', errors='replace').read()).items():
                if s.get('song_name'): r.setdefault(i, {}).setdefault(s['song_name'], (name, s.get('song_name_en') or s['song_name']))
    return r

def apply(folder, say=print):
    """changes the numbers taken by the tutorials, in all the packs of a folder: {old: new}"""
    have = songs_of(folder); moved = {}
    for i, titles in sorted(have.items()):
        if len(titles) > 1: say(L(f'  careful: song {i} is a different one in each of these packs: ', f'  cuidado: la canción {i} es distinta en cada uno de estos packs: ') + ', '.join(f'{t} ({p})' for p, t in titles.values()))
    for old in TUTORIALS:
        if old not in have: continue
        new = next(n for n in FREE if n not in have and n not in moved.values()); moved[old] = new; n = 0
        for name in sorted(os.listdir(folder)):
            pack = os.path.join(folder, name)
            for p, rel in list(packs.files(pack)) if os.path.isdir(pack) else ():
                to = _name(rel, old, new)
                if to == rel and not LISTS.search(rel): continue
                if not rel.lower().endswith(('.mp4', '.ogg')):
                    if rel.lower().endswith('.farc'):
                        try: kind, inside = farc.kind(p), farc.read(p)
                        except ValueError:   # (one of the PC game's own, which this program doesn't read)
                            if to != rel: raise
                            continue
                        fresh = {_name(k, old, new): _changed(b, old, new) for k, b in inside.items()}
                        if fresh != inside: farc.write(p, fresh, kind); n += to == rel
                    else:
                        was = open(p, 'rb').read(); data = _changed(was, old, new)
                        if data != was: _write(p, data); n += to == rel
                if to != rel:
                    q = os.path.join(pack, *to.split('/')); os.makedirs(os.path.dirname(q), exist_ok=True); n += 1
                    if os.path.exists(q): os.remove(q)   # (from an earlier run; if it is another name of the same file, replace does nothing)
                    os.replace(p, q)
                    try: os.removedirs(os.path.dirname(p))
                    except OSError: pass
        title = ' / '.join(t for _, t in have[old].values())
        say(L(f'  {title}: number {old} is a tutorial of the Switch game; now it is {new} ({n} files)', f'  {title}: el número {old} es un tutorial del juego de Switch; ahora es el {new} ({n} archivos)'))
    return moved
