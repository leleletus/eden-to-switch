"""Copies the PC packs chosen (DivaModLoader's folders, such as Eden Project's) without what only the PC game can use, and changes what the
Switch game needs otherwise. The originals are never written to."""
import concurrent.futures, fnmatch, os, shutil
from . import lyrics, pvdb, startpage, usm

SKIP = ('*.dll', '*.log', '*.pdb', '*.exe')
# the PC game's own menus and whole 2D databases, which the Switch game has otherwise (a pack's additions are mod_*_db.bin)
SKIP_2D = ('spr_db.bin', 'aet_db.bin', 'spr_nswgam_*', 'aet_nswgam_*')
START = 'spr_nswgam_adv.farc'

def found(folder):
    """the packs in a folder (or itself, or its mods/): {name: path}"""
    for f in (folder, os.path.join(folder, 'mods')):
        if not os.path.isdir(f): continue
        r = {d: os.path.join(f, d) for d in sorted(os.listdir(f), key=str.lower) if is_pack(os.path.join(f, d))}
        if r: return r
    return {os.path.basename(os.path.abspath(folder)): folder} if is_pack(folder) else {}

def is_pack(d):
    return os.path.isdir(d) and any(os.path.isdir(os.path.join(d, x)) for x in os.listdir(d) if x == 'rom' or x.startswith('rom_')) \
        or os.path.isfile(os.path.join(d, 'config.toml')) and any(os.path.isdir(os.path.join(d, x)) for x in os.listdir(d))

def files(pack):
    for root, dirs, names in os.walk(pack):
        dirs.sort()
        for n in sorted(names): yield os.path.join(root, n), os.path.relpath(os.path.join(root, n), pack).replace(os.sep, '/')

def wanted(rel):
    parts = rel.lower().split('/'); name = parts[-1]
    if 'logs' in parts[:-1] or any(fnmatch.fnmatch(name, p) for p in SKIP): return False
    return not ('2d' in parts[:-1] and any(fnmatch.fnmatch(name, p) for p in SKIP_2D))

def size(pack): return sum(os.path.getsize(p) for p, r in files(pack) if wanted(r))

def put(src, dst, link=False):
    """a copy, or the same file under another name if asked for and the disk can"""
    if os.path.lexists(dst):
        if os.path.getsize(dst) == os.path.getsize(src) and int(os.path.getmtime(dst)) == int(os.path.getmtime(src)): return
        os.remove(dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if link:
        try: os.link(src, dst); return
        except OSError: pass
    shutil.copy2(src, dst)

def lyrics_of(packs):
    """the folder with the lines of lyrics (Core has it), also when that pack is not chosen"""
    for d in packs.values():
        for n in sorted(os.listdir(d)):
            if n.lower().startswith('lyrics') and os.path.isdir(p := os.path.join(d, n)) and any(x.endswith('_en2.toml') for x in os.listdir(p)): return p

def convert(packs, out, dlc, link=False, say=print, lyric=None):
    """packs: {name: path}; dlc: numbers of the DLC the console has. What was done, in numbers."""
    have = {r.lower()[r.lower().rfind('rom/'):] for p in packs.values() for _, r in files(p) if r.lower().startswith('rom/') or '/rom/' in r.lower()}
    known = pvdb.SWITCH.union(*(pvdb.DLC[d] for d in dlc if d in pvdb.DLC)); movies = []; lost = {}; done = dict(files=0, movies=0, songs=set())
    for name, src in packs.items():
        kept = 0; list_ids = set()
        for p, rel in files(src):
            low = rel.lower(); dst = os.path.join(out, name, *rel.split('/'))
            if low.endswith('/2d/' + START):   # (Eden Project's start screen)
                try:
                    os.makedirs(os.path.dirname(dst), exist_ok=True); startpage.convert(p, dst)
                    open(os.path.join(out, name, 'start_page.txt'), 'w', newline='\n').write(startpage.ASK); kept += 1
                except (ValueError, KeyError) as e: say(f'  {name}: start screen left out: {e}')
                continue
            if not wanted(rel): continue
            kept += 1
            if low.endswith('.usm'):
                if not os.path.exists(p[:-4] + '.mp4'): movies.append((name, p, dst[:-4] + '.mp4'))
                continue
            if low.endswith('mod_pv_db.txt'):
                text = open(p, encoding='utf-8', errors='surrogateescape', newline='').read(); s = pvdb.songs(text)
                bad = {i for i, x in s.items() if i not in known and any(n not in have for n in pvdb.needs(x))}; list_ids |= set(s) - bad
                if bad: lost[name] = {i: s[i].get('song_name_en') or s[i].get('song_name') or '?' for i in sorted(bad)}
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                lyrics.replace(dst, pvdb.without(text, bad).encode('utf-8', 'surrogateescape')); continue
            put(p, dst, link)
        done['files'] += kept; done['songs'] |= list_ids
        say(f'  {name}: {kept} files' + (f', {len(list_ids)} songs in its list' if list_ids else ''))
    if movies:
        say(f'  {len(movies)} movies...')
        def one(m):
            if os.path.exists(m[2]) and os.path.getmtime(m[2]) >= os.path.getmtime(m[1]): return
            os.makedirs(os.path.dirname(m[2]), exist_ok=True); usm.convert(m[1], m[2])
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            for job, m in [(pool.submit(one, m), m) for m in movies]:
                try: job.result(); done['movies'] += 1
                except Exception as e: say(f'  {m[0]}: {os.path.basename(m[1])}: movie not converted: {e}')
    if lyric: done['lyrics'], _ = lyrics.add(out, lyric, say)
    done['lost'] = lost
    return done
