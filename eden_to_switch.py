#!/usr/bin/env python3
"""Eden Project (and other PC packs of Project DIVA Mega Mix+) to the Switch game: Switch 1 (Atmosphère) and Switch 2 (nx2-flow).
Without arguments it opens its window (or asks here, with --text). Only Python 3.9 or later is needed. The PC folder is never written to."""
import argparse, json, os, re, shutil, sys, urllib.error
from edenlib import gamebanana, guide, lang, layout, lyrics, packs, pvdb, renumber, voices, wholelists
from edenlib.lang import L
HERE = os.path.dirname(os.path.abspath(__file__)); MARK = '.eden-to-switch.json'; BIG = 'MissingEditMotionsOPD'
# (their pages may hold other files too: the one whose name starts so)
FT = ('Mod', 652898, 'ft_', 'FT shaders'); SEGA = ('Sound', 46393, 'project_diva_psp_sega', 'SEGA voice')
gb = lambda n: f'{n / 1e9:.1f} GB'

def packaged():
    """inside the Linux AppImage: other programs (7-Zip, ffmpeg, the file manager) get the system's libraries, not the package's, and the
    certificates for the downloads are looked for where each distribution has them"""
    if not (getattr(sys, 'frozen', False) and sys.platform == 'linux'): return
    was = os.environ.pop('LD_LIBRARY_PATH_ORIG', ''); os.environ.pop('LD_LIBRARY_PATH', None)
    if was: os.environ['LD_LIBRARY_PATH'] = was
    if not os.environ.get('SSL_CERT_FILE'):
        for p in ('/etc/ssl/certs/ca-certificates.crt', '/etc/pki/tls/certs/ca-bundle.crt', '/etc/ssl/ca-bundle.pem', '/etc/ssl/cert.pem'):
            if os.path.isfile(p): os.environ['SSL_CERT_FILE'] = p; break

def places():
    """where the PC game's mods usually are"""
    game = os.path.join('steamapps', 'common', 'Hatsune Miku Project DIVA Mega Mix Plus'); h = os.path.expanduser('~')
    roots = [os.path.join(h, '.local/share/Steam'), os.path.join(h, '.steam/steam'), os.path.join(h, '.var/app/com.valvesoftware.Steam/.local/share/Steam')]
    if os.name == 'nt': roots = [os.path.join(d + ':\\', x) for d in 'CDEFGH' for x in ('Program Files (x86)\\Steam', 'SteamLibrary', 'Steam')]
    return [p for r in roots if os.path.isdir(p := os.path.join(r, game, 'mods'))]

def reference(x):
    """gb:123, gb:Sound/123 or the page's address -> (kind, number)"""
    m = re.fullmatch(r'(?:gb:)?(?:(Mod|Sound)/)?(\d+)', x, re.I) or re.search(r'gamebanana\.com/(mod|sound)s/(\d+)', x, re.I)
    return ((m[1] or 'Mod').capitalize(), int(m[2])) if m else None

def fetch(ref, store, ask=None):
    """(what the page says, the unpacked folder)"""
    p = gamebanana.page(ref[1], ref[0])
    if not p['files']: raise ValueError(L('it has no files', 'no tiene archivos'))
    named = [i for i, f in enumerate(p['files']) if len(ref) > 2 and f['name'].lower().startswith(ref[2])]
    if len(ref) > 2 and not named: raise ValueError(L('its page no longer has the file this program knows', 'su página ya no tiene el archivo que este programa conoce'))
    f = p['files'][named[0] if named else ask(p) if ask and len(p['files']) > 1 else 0]
    print(L(f'  {p["name"]}, by {p["author"]} ({f["name"]}, {f["size"] / 1e6:.0f} MB)', f'  {p["name"]}, de {p["author"]} ({f["name"]}, {f["size"] / 1e6:.0f} MB)'), flush=True)
    folder = os.path.join(store, f'{ref[0]}_{ref[1]}'); return p, gamebanana.unpack(gamebanana.download(f, folder), os.path.join(folder, 'files'))

def dlc_list(text):
    if text in ('all', 'none'): return sorted(pvdb.DLC) if text == 'all' else []
    r = sorted({int(x) for x in re.split(r'[,\s]+', text.strip()) if x})
    if any(n not in range(1, 38) for n in r): raise ValueError(L('DLC go from 1 to 37', 'los DLC van del 1 al 37'))
    return r

def run(a, ask=None):
    have = packs.found(a.eden)
    if not have: raise ValueError(L(f'no packs in {a.eden}', f'no hay packs en {a.eden}'))
    want = list(have) if a.packs == 'all' else [x.strip() for x in a.packs.split(',') if x.strip()]
    if bad := [x for x in want if x not in have]: raise ValueError(L('no such pack: ', 'no existe el pack: ') + ', '.join(bad))
    if a.no_opd: want = [x for x in want if x != BIG]
    chosen = {n: have[n] for n in want}; dlc = dlc_list(a.dlc); out = os.path.abspath(a.out); src = os.path.realpath(a.eden)
    if (os.path.realpath(out) + os.sep).startswith(src + os.sep) or (src + os.sep).startswith(os.path.realpath(out) + os.sep): raise ValueError(L('the result cannot go inside the PC folder, or hold it', 'el resultado no puede ir dentro de la carpeta de PC, ni contenerla'))
    mark = os.path.join(out, MARK)
    if os.path.isdir(out) and os.listdir(out) and not os.path.isfile(mark): raise ValueError(L(f'{out} is not empty: choose a new folder', f'{out} no está vacía: elige una carpeta nueva'))
    os.makedirs(out, exist_ok=True); need = sum(packs.size(p) for p in chosen.values()); numbers = (1, 2) if a.console == 'both' else (int(a.console),)
    done = json.load(open(mark, encoding='utf-8')) if os.path.isfile(mark) else {'made': []}
    if not done['made'] and (free := shutil.disk_usage(out).free) < need * 1.05: raise ValueError(L(f'{gb(need)} are needed and there are {gb(free)} free', f'hacen falta {gb(need)} y hay {gb(free)} libres'))
    consoles = {n: layout.Console(n, out) for n in numbers}; first = consoles[numbers[0]]
    # what an earlier run left and nobody asks for now (only this program's own folders, by the list it kept)
    for rel in done['made']:
        p = os.path.join(out, *rel.split('/'))
        if os.path.basename(p) not in chosen and os.path.isdir(p) and os.path.realpath(p).startswith(os.path.realpath(out) + os.sep): shutil.rmtree(p)
    for n in (1, 2): layout.Console(n, out).clear()
    keep = lambda names: (done['made'].extend(r for c in consoles.values() for n in names if (r := os.path.relpath(os.path.join(c.packs, n), out).replace(os.sep, '/')) not in done['made']), json.dump(done, open(mark, 'w', encoding='utf-8')))
    keep(chosen); pages = []; more = []
    print(L(f'{len(chosen)} packs, {gb(need)}', f'{len(chosen)} packs, {gb(need)}'), flush=True)
    facts = packs.convert(chosen, first.packs, dlc, a.link, lambda s: print(s, flush=True), packs.lyrics_of(have)); facts['no_dances'] = [d for d in pvdb.DANCES if d not in dlc]
    store = a.downloads or os.path.join(out, 'downloads'); wish = ([('gb', FT)] if a.future_tone else []) + ([('gb', SEGA)] if a.sega_voice else []) + [('any', x) for x in a.extra]
    if wish: print(L('Other mods', 'Otros mods'), flush=True)
    for kind, x in wish:
        try:
            if kind == 'any' and os.path.exists(x):
                name, folder = os.path.splitext(os.path.basename(os.path.abspath(x)))[0], x
                if os.path.isfile(x): folder = gamebanana.unpack(x, os.path.join(store, 'local_' + layout.slug(name)))
            else:
                ref = x if kind == 'gb' else reference(x)
                if not ref: raise ValueError(L('neither a file nor a GameBanana number', 'ni es un archivo ni un número de GameBanana'))
                p, folder = fetch(ref, store, ask if kind == 'any' else None); pages.append(p); name = ref[3] if kind == 'gb' else p['name']
            for c in consoles.values(): layout.extra(c, name, folder)
            if pk := dict(layout.inside(folder, name)[0]):
                keep(pk); r = packs.convert(pk, first.packs, dlc, False, lambda s: print(s, flush=True)); more += pk
                facts['songs'] |= r['songs']; facts['movies'] += r['movies']; facts['lost'].update(r['lost'])
        except (ValueError, OSError, KeyError, urllib.error.URLError) as e: y = x if kind == 'any' else f'{x[0]}/{x[1]}'; print(L(f'  LEFT OUT {y}: {e}', f'  SE QUEDA FUERA {y}: {e}'), flush=True); facts.setdefault('failed', []).append(y)
    if os.path.isdir(p := os.path.join(first.packs, voices.PACK)): shutil.rmtree(p)   # (made again each time)
    moved = renumber.apply(first.packs, lambda s: print(s, flush=True)); facts['songs'] = {moved.get(i, i) for i in facts['songs']}
    wholelists.apply(first.packs, lambda s: print(s, flush=True))
    keep([voices.PACK])
    if more: voices.join(first.packs, more, lambda s: print(s, flush=True))
    if a.add_voice: print(L('Added voices', 'Voces añadidas'), flush=True)
    for v in a.add_voice:
        song, sound, *rest = v.split('|')
        voices.add(first.packs, moved.get(int(song), int(song)), sound, rest[1] if len(rest) > 1 else None, rest[0] if rest else None)
    for n in numbers[1:]: layout.tree(first.packs, consoles[n].packs, True)   # (the same files under two names, if the disk can)
    # the lyrics: a small mod of its own for each other kind on a Switch 2, to turn on or off in nx2-flow
    lines = packs.lyrics_of(have); before = {new: old for old, new in moved.items()}; facts['lyrics'] = a.lyrics; facts['lyrics_sets'] = {}
    if 2 in consoles:
        for kind in lyrics.KINDS:
            if kind != a.lyrics:
                good, bad = lyrics.write(first.packs, os.path.join(consoles[2].home, 'modsets', 'lyrics_' + kind, 'romfs', 'mods'), kind, lines, before)
                if good: facts['lyrics_sets'][kind] = (len(good), len(bad))
    if a.lyrics != 'english':
        good, bad = lyrics.write(first.packs, first.packs, a.lyrics, lines, before)
        print(L(f'Lyrics in {a.lyrics}: {len(good)} songs; {len(bad)} stay in English', f'Letras en {dict(romaji="romaji", japanese="japonés")[a.lyrics]}: {len(good)} canciones; {len(bad)} se quedan en inglés'))
        for n in numbers[1:]:
            for p in lyrics.lists(first.packs): packs.put(p, os.path.join(consoles[n].packs, os.path.relpath(p, first.packs)), True)
    for c in consoles.values(): c.plugin(); c.config(more, a.bot); facts['bot'] = a.bot
    guide.credits(out, pages, HERE); text = guide.instructions(out, consoles, facts)
    if facts['lost']:
        print(L('Songs left out, as their files are in DLC you do not have:', 'Canciones que se quedan fuera, porque sus archivos van en DLC que no tienes:'))
        for x in guide.left_out(facts['lost']): print('  ' + x)
    print(L(f'\nDone: {len(facts["songs"])} songs, {facts["movies"]} movies. Now read {text}', f'\nHecho: {len(facts["songs"])} canciones, {facts["movies"]} vídeos. Ahora lee {text}'))
    return 1 if facts.get('failed') else 0

def look(words):
    r = gamebanana.search(words)
    for i, (n, name, who, game) in enumerate(r, 1): print(f'  {i:2}. {name} — {who} [{game}]  gb:{n}')
    if not r: print(L('  nothing found', '  nada'))
    return r

def wizard(a):
    q = lambda text, default='': input(f'{text}' + (f' [{default}]' if default else '') + ': ').strip().strip('"') or default
    def yes(text, default=True):
        r = q(text, L('Y/n', 'S/n') if default else L('y/N', 's/N')).lower(); return default if '/' in r else r[:1] in ('y', 's')
    if q('English / Español (en/es)', lang.code).lower().startswith('es'): lang.code = 'es'
    else: lang.code = 'en'
    print(L('\nEden Project for the Switch. You need your own game (1.0.6) and a console that runs homebrew.\nThe PC files are only read. Almost all of this is other people\'s work: see CREDITS.md.\n',
            '\nEden Project para la Switch. Necesitas tu propio juego (1.0.6) y una consola con homebrew.\nLos archivos de PC solo se leen. Casi todo esto es trabajo de otras personas: mira CREDITS.md.\n'))
    near = places()
    while True:
        a.eden = q(L('Folder with Eden Project (its packs, or the PC game\'s "mods")', 'Carpeta de Eden Project (sus packs, o la "mods" del juego de PC)'), near[0] if near else '')
        have = packs.found(a.eden) if a.eden else {}
        if have: break
        print(L('  no packs there', '  ahí no hay packs'))
    names = list(have)
    for i, n in enumerate(names, 1): print(f'  {i:2}. {n} ({packs.size(have[n]) / 1e9:.2f} GB)')
    pick = q(L('Packs: "all" or their numbers (1,3,5). Core is needed by the others', 'Packs: "all" (todos) o sus números (1,3,5). Core les hace falta a los demás'), 'all')
    a.packs = 'all' if pick == 'all' else ','.join(names[int(x) - 1] for x in re.split(r'[,\s]+', pick) if x)
    a.console = {'1': '1', '2': '2'}.get(q(L('Console: 1 (Atmosphère), 2 (nx2-flow) or both', 'Consola: 1 (Atmosphère), 2 (nx2-flow) o both (las dos)'), 'both'), 'both')
    a.dlc = q(L('DLC you have: all, none, or their numbers (the end of the title id: ...B001 is 1)', 'DLC que tienes: all (todos), none (ninguno) o sus números (el final del id: ...B001 es el 1)'), 'all')
    a.future_tone = yes(L('Future Tone look: download the shaders by LegoSuperMarioSonicMoon from GameBanana?', 'Aspecto Future Tone: ¿descargar de GameBanana los shaders de LegoSuperMarioSonicMoon?'))
    a.sega_voice = yes(L('SEGA logo with its voice: download the mod by SuperOkazaki from GameBanana?', 'Logo de SEGA con su voz: ¿descargar de GameBanana el mod de SuperOkazaki?'))
    a.bot = yes(L('Bot: a key (ZR) that makes the game play by itself, without scores?', 'Bot: ¿una tecla (ZR) para que el juego toque solo, sin puntuación?'), False)
    a.lyrics = {'2': 'english', '3': 'japanese'}.get(q(L('Lyrics: 1 as they are sung, in Latin letters (romaji); 2 the English translation, as on the PC; 3 Japanese', 'Letras: 1 como se cantan, en nuestro alfabeto (romaji); 2 la traducción al inglés, como en el PC; 3 japonés'), '1'), 'romaji')
    while words := q(L('Look for another mod in GameBanana (songs, voices...); Enter to go on', 'Buscar otro mod en GameBanana (canciones, voces...); Enter para seguir')):
        try: r = look(words)
        except (OSError, ValueError) as e: print(f'  {e}'); continue
        a.extra += [f'gb:{r[int(x) - 1][0]}' for x in re.split(r'[,\s]+', q(L('Which ones? (numbers, or Enter for none)', '¿Cuáles? (números, o Enter para ninguno)'))) if x.isdigit() and 0 < int(x) <= len(r)]
    while s := q(L('Add a voice of your own to a song: its number (pv); Enter to go on', 'Añadir una voz tuya a una canción: su número (pv); Enter para seguir')):
        a.add_voice.append('|'.join((s, q('.ogg'), q(L('Who sings (MIK, RIN, LEN, LUK, MEI, KAI, HAK, NER, SAK, TET or a name)', 'Quién canta (MIK, RIN, LEN, LUK, MEI, KAI, HAK, NER, SAK, TET o un nombre)'), 'MIK'), q(L('Name in the list', 'Nombre en la lista'), 'Cover'))))
    a.out = q(L('New folder for the result', 'Carpeta nueva para el resultado'), os.path.join(os.path.expanduser('~'), 'eden_switch'))
    def which(p):
        for i, f in enumerate(p['files'], 1): print(f'  {i}. {f["name"]} ({f["size"] / 1e6:.0f} MB) {f["about"]}')
        x = q(L(f'Which file of "{p["name"]}"', f'Qué archivo de "{p["name"]}"'), '1'); return int(x) - 1 if x.isdigit() and 0 < int(x) <= len(p['files']) else 0
    return which

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    o = p.add_argument
    o('--eden', help="folder with the PC packs, or the PC game's mods"); o('--out', help='new folder for the result')
    o('--console', choices=('1', '2', 'both'), default='both'); o('--packs', default='all', help='all, or their names: a,b,c')
    o('--no-opd', action='store_true', help=f'leave out {BIG} (physics recorded by hand, 14 GB)'); o('--dlc', default='all', help='all, none or 1,2,33')
    o('--future-tone', action='store_true', help="download the Future Tone shaders"); o('--sega-voice', action='store_true', help='download the SEGA logo with its voice')
    o('--bot', action='store_true', help='with the bot: ZR in the song list makes the game play by itself (it keeps no scores)'); o('--text', action='store_true', help='ask here, without the window')
    o('--lyrics', choices=lyrics.KINDS, default='romaji', help='the lyrics shown: as they are sung, in Latin letters (romaji); the English translation, as on the PC; or Japanese')
    o('--extra', action='append', default=[], metavar='MOD', help='another mod: a folder, a .zip, gb:123, gb:Sound/123 or its GameBanana address (may be repeated)')
    o('--add-voice', action='append', default=[], metavar='SONG|FILE.ogg|SINGER|NAME', help='another voice for a song (may be repeated)')
    o('--search', metavar='WORDS', help='look in GameBanana and end'); o('--list', action='store_true', help='show the packs found and end')
    o('--link', action='store_true', help='do not copy what stays the same: link it (same disk; do not edit the result)'); o('--downloads', help='folder for the downloads'); o('--lang', choices=('en', 'es'))
    a = p.parse_args(); lang.code = a.lang or lang.code
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(errors='replace')
    try:
        if a.search: return 0 if look(a.search) else 1
        if a.list:
            for n, d in packs.found(a.eden or (places() or ['.'])[0]).items(): print(f'{packs.size(d) / 1e9:7.2f} GB  {n}')
            return 0
        if not a.eden and not a.text:
            try: from edenlib import window; return window.main(a, run, places)
            except Exception as e:   # (no tkinter, or no screen)
                if type(e).__name__ not in ('ImportError', 'ModuleNotFoundError', 'TclError'): raise
                print(L('(no window here: ', '(aquí no hay ventana: ') + f'{e})')
        ask = wizard(a) if not a.eden else None
        if not a.out: p.error('--out')
        return run(a, ask)
    except (ValueError, OSError) as e: print(f'\nERROR: {e}', file=sys.stderr); return 2
    except (KeyboardInterrupt, EOFError): print(); return 130
if __name__ == '__main__': packaged(); sys.exit(main())
