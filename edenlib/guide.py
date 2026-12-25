"""The text files that go with the result: what to copy, what to know and whose work it is."""
import os
from . import gamebanana, pvdb
from .lang import L

def left_out(lost):
    """the songs whose files the console does not have, by the DLC that brings them"""
    songs = {i: n for p in lost.values() for i, n in p.items()}; r = []
    for d, ids in pvdb.DLC.items():
        if got := [songs.pop(i) for i in ids if i in songs]: r.append(f'DLC {d}: ' + ', '.join(got))
    return r + ([L('no known DLC: ', 'de ningún DLC conocido: ') + ', '.join(f'{i} {n}' for i, n in songs.items())] if songs else [])

def instructions(out, consoles, facts):
    r = [L('EDEN PROJECT ON THE SWITCH: HOW TO INSTALL IT', 'EDEN PROJECT EN LA SWITCH: CÓMO INSTALARLO'), '=' * 48, '',
         L('BEFORE ANYTHING', 'ANTES DE NADA'),
         L('* You need your own game: Hatsune Miku Project DIVA Mega Mix, version 1.0.6 (01001CC00FA1A000). Nothing of the game is in here.',
           '* Necesitas tu propio juego: Hatsune Miku Project DIVA Mega Mix, versión 1.0.6 (01001CC00FA1A000). Aquí no va nada del juego.'),
         L('* Your console must already run homebrew. Doing that has its own risks (a ban, or a console that does not start): they are yours.',
           '* Tu consola ya tiene que poder usar homebrew. Hacer eso tiene sus propios riesgos (un baneo o una consola que no arranca) y son tuyos.'),
         L('* Do not go online with mods. Make a copy of your save and of your SD card first.', '* No te conectes a internet con mods. Antes haz una copia de tu partida y de tu tarjeta SD.'),
         L('* These files are for you: most of their authors ask for permission before anyone shares or changes their work.',
           '* Estos archivos son para ti: la mayoría de sus autores pide que se les pregunte antes de compartir o cambiar su trabajo.'), '',
         L('WHAT THERE IS', 'QUÉ HAY'), f'* {len(facts["songs"])} ' + L('songs in the packs’ lists', 'canciones en las listas de los packs') + f', {facts["movies"]} ' + L('movies converted', 'vídeos convertidos')]
    if facts['lost']:
        r += [L('* Left out, as they need files your DLC do not have:', '* Fuera, porque necesitan archivos que tus DLC no tienen:')] + ['    ' + x for x in left_out(facts['lost'])]
    if facts['no_dances']:
        r += [L(f'* Without DLC {", ".join(map(str, facts["no_dances"]))} the characters of many Edit songs will stand still or slide: their dances are in those DLC.',
                f'* Sin los DLC {", ".join(map(str, facts["no_dances"]))}, los personajes de muchas canciones Edit se quedarán quietos o se deslizarán: sus bailes van en esos DLC.')]
    r.append('')
    if 1 in consoles:
        r += [L('SWITCH 1 (Atmosphère)', 'SWITCH 1 (Atmosphère)'), L('1. Copy what is inside "switch1_sd" to the root of the SD card (join the folders).', '1. Copia lo que hay dentro de "switch1_sd" a la raíz de la SD (junta las carpetas).'),
              L('2. Start the game with Atmosphère. The first start takes longer.', '2. Abre el juego con Atmosphère. La primera vez tarda más.'),
              L('* It works in an emulator, but it has NOT been tested on a real Switch 1. If it goes slowly, turn the Future Tone look off (L3),',
                '* Funciona en un emulador, pero NO se ha probado en una Switch 1 de verdad. Si va lento, apaga el aspecto Future Tone (L3)'),
              L('  or lower res_scaler in MikuMikuSwitchPlugin/config.toml (0.75 now; it only changes the 3D size in the Future Tone look).',
                '  o baja res_scaler en MikuMikuSwitchPlugin/config.toml (ahora 0.75; solo cambia el tamaño del 3D con el aspecto Future Tone).'),
              L('* To remove it: delete atmosphere/contents/01001CC00FA1A000.', '* Para quitarlo: borra atmosphere/contents/01001CC00FA1A000.'), '']
    if 2 in consoles:
        sets = '|'.join(consoles[2].sets)
        r += [L('SWITCH 2 (nx2-flow)', 'SWITCH 2 (nx2-flow)'),
              L('* It needs an nx2-flow LATER than 0.9.2, with code mods, sdcard=on and the C++ exceptions fix (pull requests 177, 184 and 185). Older ones will not start it. Until the official one is out, there is a temporary build: https://github.com/leleletus/nx2-flow/releases/tag/v0.9.2-open-prs-20261225',
                '* Necesita un nx2-flow POSTERIOR a la 0.9.2, con mods de código, sdcard=on y el arreglo de las excepciones de C++ (pull requests 177, 184 y 185). Los anteriores no lo abren. Mientras no salga la oficial, hay una compilación temporal: https://github.com/leleletus/nx2-flow/releases/tag/v0.9.2-open-prs-20261225'),
              L('1. Copy what is inside "switch2_sd" to the root of the SD card (join the folders).', '1. Copia lo que hay dentro de "switch2_sd" a la raíz de la SD (junta las carpetas).'),
              L('2. In nx2-flow/01001cc00fa1a000/game.cfg (make it if there is none) leave these lines, and only one of each:',
                '2. En nx2-flow/01001cc00fa1a000/game.cfg (créalo si no está) deja estas líneas, y solo una de cada:'),
              '', f'modson={sets}', 'sdcard=on', 'refresh=60', '',
              L('   If modson= had other mods, keep them after these, separated by |. Only ONE may have an exefs/subsdk9.',
                '   Si en modson= había otros mods, déjalos detrás de estos, separados por |. Solo UNO puede tener exefs/subsdk9.'),
              *([L(f'* The lyrics are in {dict(english="English, as on the PC", romaji="Latin letters, as they are sung (romaji; English where Eden Project has none)", japanese="Japanese")[facts.get("lyrics", "romaji")]}. To see them otherwise, turn one of these mods on in nx2-flow (the game’s options > Mods), only one, and turn it off to go back:',
                   f'* Las letras están en {dict(english="inglés, como en el PC", romaji="nuestro alfabeto, como se cantan (romaji; en inglés donde Eden Project no lo trae)", japanese="japonés")[facts.get("lyrics", "romaji")]}. Para verlas de otra forma, activa uno de estos mods en nx2-flow (opciones del juego > Mods), solo uno, y apágalo para volver:')]
                + [f'    lyrics_{k}: {a} ' + L('songs', 'canciones') + (L(f' ({b} have no such lines and stay as they are)', f' ({b} no tienen esas líneas y se quedan como están)') if b else '') for k, (a, b) in facts['lyrics_sets'].items()] if facts.get('lyrics_sets') else []),
              L('* Everything is drawn at 1080p, docked and handheld. Of the plugin’s settings, those that were off when it was built may do nothing here.',
                '* Todo se dibuja a 1080p, en el dock y en portátil. De los ajustes del plugin, los que estaban apagados al compilarlo aquí pueden no hacer nada.'),
              L('* To remove it: take those names out of modson=, delete their folders in modsets, and exefs_patches/miku_plugin.',
                '* Para quitarlo: saca esos nombres de modson=, borra sus carpetas de modsets y exefs_patches/miku_plugin.'), '']
    r += [L('IN THE GAME (song list)', 'EN EL JUEGO (lista de canciones)'), L('* L3: Future Tone look on/off.', '* L3: aspecto Future Tone sí/no.') + (L('   ZR: the bot plays (its scores are not saved).', '   ZR: juega el bot (sus puntuaciones no se guardan).') if facts.get('bot') else ''),
          L(f'* The bot (ZR in the song list, no scores) is {"on" if facts.get("bot") else "off: nothing in the game mentions it"}. bot_play in the plugin’s config.toml changes it.',
            f'* El bot (ZR en la lista, sin puntuaciones) está {"activado" if facts.get("bot") else "apagado: nada en el juego lo menciona"}. Se cambia con bot_play, en el config.toml del plugin.'),
          L('* Other voices: in the song’s options, "Change Vocals".', '* Otras voces: en las opciones de la canción, "Change Vocals".'),
          L('* Mix Mode only lists the songs that have notes for it: those of PC packs have none.', '* Mix Mode solo enseña las canciones que tienen notas para él: las de packs de PC no las tienen.'), '',
          L('Whose work this is: CREDITS.txt. Please read it.', 'De quién es todo este trabajo: CREDITS.txt. Léelo, por favor.')]
    path = os.path.join(out, L('READ_ME.txt', 'LEEME.txt')); open(path, 'w', encoding='utf-8', newline='\r\n').write('\n'.join(r) + '\n'); return path

def credits(out, pages, here):
    text = open(os.path.join(here, 'CREDITS.md'), encoding='utf-8').read()
    if pages: text += '\n' + L('## Mods downloaded for this copy', '## Mods descargados para esta copia') + '\n\n' + '\n\n'.join(gamebanana.credit(p) for p in pages) + '\n'
    open(os.path.join(out, 'CREDITS.txt'), 'w', encoding='utf-8', newline='\r\n').write(text)
