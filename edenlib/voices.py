"""Another voice for a song ("Change Vocals" in its options): an .ogg aligned with the song's own one. It goes in a pack of its own
with the song's whole entry, as the game takes each song from one pack only."""
import os, re, shutil, struct
from . import pvdb
from .lang import L
PACK = 'AddedVoices'
WHO = {'MIK': ('Hatsune Miku', '初音ミク'), 'RIN': ('Kagamine Rin', '鏡音リン'), 'LEN': ('Kagamine Len', '鏡音レン'), 'LUK': ('Megurine Luka', '巡音ルカ'), 'MEI': ('MEIKO', 'MEIKO'),
       'KAI': ('KAITO', 'KAITO'), 'HAK': ('Yowane Haku', '弱音ハク'), 'NER': ('Akita Neru', '亞北ネル'), 'SAK': ('Sakine Meiko', '咲音メイコ'), 'TET': ('Kasane Teto', '重音テト')}

def ogg(path):
    """(rate, channels, seconds) of an Ogg Vorbis file"""
    with open(path, 'rb') as f:
        head = f.read(64); f.seek(0, 2); size = f.tell(); f.seek(max(0, size - 70000)); tail = f.read()
    if head[:4] != b'OggS' or head[28:35] != b'\x01vorbis': raise ValueError(L('it is not an Ogg Vorbis file (.ogg)', 'no es un archivo Ogg Vorbis (.ogg)'))
    channels, rate = struct.unpack_from('<BI', head, 39); last = tail.rfind(b'OggS')
    return rate, channels, struct.unpack_from('<q', tail, last + 6)[0] / rate

def read(path): return open(path, encoding='utf-8', errors='surrogateescape', newline='').read()

def date(s):
    m = re.match(r'\d+', s.get('date', '')); return int(m[0]) if m else 0

def listed(packs, skip=()):
    """{song: (pack, its settings)}: of the packs that have it, the game keeps the one with the greatest date=, whatever their order"""
    r = {}
    for n in sorted(os.listdir(packs)):
        db = os.path.join(packs, n, 'rom', 'mod_pv_db.txt')
        if n not in skip and os.path.isfile(db):
            for i, s in pvdb.songs(read(db)).items():
                if i not in r or date(s) > date(r[i][1]): r[i] = (n, s)
    return r

def write(packs, song, s, after):
    """the song's entry in this program's own pack, with a date that wins over the others"""
    s = dict(s, date=str(after + 1)); root = os.path.join(packs, PACK); db = os.path.join(root, 'rom', 'mod_pv_db.txt'); os.makedirs(os.path.join(root, 'rom', 'sound', 'song'), exist_ok=True)
    text = pvdb.without(read(db), {song}) if os.path.exists(db) else ''
    lines = text.splitlines() + [f'pv_{song:03d}.{k}={s[k]}' for k in s]   # (the game looks for the keys as in a dictionary: pv_1013 goes before pv_220)
    text = ''.join(l + '\r\n' for l in sorted(lines, key=lambda l: l.split('=')[0]))
    for p, data in ((db, text.encode('utf-8', 'surrogateescape')), (os.path.join(root, 'config.toml'), b'enabled = true\nname = "Added voices"\ninclude = ["."]\n')):
        if os.path.lexists(p): os.remove(p)
        open(p, 'wb').write(data)

def number(s): return int(s.get('another_song.length', '0') or 0)
def charts(s): return [x for x in pvdb.needs(s) if x.endswith('.dsc')]

def join(packs, added, say=print):
    """a mod that brings another voice for a song that is also in the packs chosen would hide the voices those have: all of them together"""
    base = listed(packs, (*added, PACK)); some = False
    for n in added:
        db = os.path.join(packs, n, 'rom', 'mod_pv_db.txt')
        for i, s in (pvdb.songs(read(db)).items() if os.path.isfile(db) else ()):
            if i not in base or not number(s) or charts(s) != charts(base[i][1]): continue   # (another chart: that mod is for something else)
            was = dict(base[i][1]); have = {was.get(f'another_song.{q}.song_file_name', '').lower() for q in range(number(was))} | {was.get('song_file_name', '').lower()}; k = number(was)
            if not k: was.update({x: v for x, v in s.items() if x.startswith('another_song.0.')}); k = 1
            new = [q for q in range(1, number(s)) if (f := s.get(f'another_song.{q}.song_file_name', '').lower()) and f not in have]
            if not new: continue
            for q in new:
                was.update({f'another_song.{k}.' + x.split('.', 2)[2]: v for x, v in s.items() if x.startswith(f'another_song.{q}.')}); k += 1
            was['another_song.length'] = str(k); base[i] = (PACK, was); some = True
            write(packs, i, was, max(date(was), date(s)))
            say(L(f'  {was.get("song_name_en", i)}: {k} voices now', f'  {was.get("song_name_en", i)}: ahora tiene {k} voces'))
    return some

def add(packs, song, sound, name=None, singer=None, say=print):
    """song: its number; sound: the .ogg; name: how the list shows it; singer: MIK, RIN... or any name"""
    have = listed(packs)
    if song not in have: raise ValueError(L(f'song {song} is not in the packs chosen (for the game\'s own songs, use a ready-made mod: it brings the song\'s entry)',
                                            f'la canción {song} no está en los packs elegidos (para las del propio juego usa un mod ya hecho, que trae la ficha de la canción)'))
    pack, s = have[song]; rate, channels, long = ogg(sound)
    if rate != 44100: say(L(f'  WARNING: {os.path.basename(sound)} is at {rate} Hz; the game wants 44100', f'  AVISO: {os.path.basename(sound)} va a {rate} Hz; el juego quiere 44100'))
    own = next((p for n in os.listdir(packs) if s.get('song_file_name') and os.path.isfile(p := os.path.join(packs, n, *s['song_file_name'].split('/')))), None)
    if own and abs((was := ogg(own)[2]) - long) > 1:
        say(L(f'  WARNING: the new voice lasts {long:.1f} s and the song {was:.1f} s: if they do not start together the notes will be off',
              f'  AVISO: la voz nueva dura {long:.1f} s y la canción {was:.1f} s: si no empiezan a la vez, las notas irán descuadradas'))
    title, title_en = s.get('song_name', '?'), s.get('song_name_en') or s.get('song_name', '?'); n = int(s.get('another_song.length', '0') or 0); new = dict(s)
    if n < 1:   # (the song's own voice counts as the first)
        who = [s[k] for k in (f'performer.{q}.chara' for q in range(6)) if s.get(k)] or ['MIK']
        new.update({'another_song.0.name': title, 'another_song.0.name_en': title_en, 'another_song.0.vocal_disp_name': '&'.join(WHO.get(w, (w, w))[1] for w in dict.fromkeys(who)),
                    'another_song.0.vocal_disp_name_en': ' & '.join(WHO.get(w, (w, w))[0] for w in dict.fromkeys(who))}); n = 1
    en, jp = WHO.get((singer or '').upper(), (singer or name or 'Cover',) * 2); file = f'rom/sound/song/pv_{song}_added_{n}.ogg'
    new.update({f'another_song.{n}.name': name or title, f'another_song.{n}.name_en': name or title_en, f'another_song.{n}.vocal_disp_name': jp, f'another_song.{n}.vocal_disp_name_en': en,
                f'another_song.{n}.song_file_name': file, 'another_song.length': str(n + 1)})
    write(packs, song, new, date(s))
    shutil.copyfile(sound, os.path.join(packs, PACK, *file.split('/')))
    say(L(f'  {title_en}: voice {n + 1} is now {name or en}', f'  {title_en}: la voz {n + 1} es ahora {name or en}'))
