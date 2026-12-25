# eden-to-switch

*(Español más abajo)*

Turns the PC folder of **Eden Project** (and other song packs of *Hatsune Miku: Project DIVA Mega Mix+*) into a mod for the Switch game, *Project DIVA Mega Mix*:

- **Switch 1**, with Atmosphère.
- **Switch 2**, with [nx2-flow](https://github.com/Olmectron/nx2-flow).

It changes what the Switch game reads otherwise: the movies (USM to MP4, without re-encoding), the lyrics that the PC draws with a DLL, and Eden Project's start screen with its voice. It leaves out the songs whose files are in a DLC you do not have, and tells you which DLC.

## Before you start

- **Nothing of the game or of Eden Project is in here.** You need your own game (`01001CC00FA1A000`, version 1.0.6) and your own download of [Eden Project](https://gamebanana.com/mods/405848).
- Your console must already run homebrew. That has its own risks, and they are yours. Do not go online with mods, and copy your save first.

| | Switch 2 | Switch 1 |
|---|---|---|
| System | one that [kaiHEN](https://ouncebrew.github.io/kaihensite/) `20261201` or later supports (tested: 23.0.1) | any with [Atmosphère](https://github.com/Atmosphere-NX/Atmosphere) |
| Loader | **nx2-flow later than 0.9.2** (see below) | Atmosphère itself |
| Game | *Project DIVA Mega Mix* `01001CC00FA1A000`, update 1.0.6, dumped by you (`.nsp`, `.xci` or `.nup`) | the same, installed |
| Also | nx2-flow's [Switch modules](https://github.com/Olmectron/nx2-flow/blob/main/docs/wiki/Switch-modules.md), taken once from your own console by nx2-flow | |
| Tested on a real console | **Yes** | **No, only in an emulator.** Reports are welcome |

### Which nx2-flow (Switch 2)

Either of these two:

1. **The official one**, from [Olmectron's releases](https://github.com/Olmectron/nx2-flow/releases), as soon as there is a version **later than 0.9.2** that includes [#184](https://github.com/Olmectron/nx2-flow/pull/184) and [#185](https://github.com/Olmectron/nx2-flow/pull/185) ([#186](https://github.com/Olmectron/nx2-flow/pull/186) and [#187](https://github.com/Olmectron/nx2-flow/pull/187) are recommended). Its notes will say so. **On 25 December 2026 there is none yet**: 0.9.2 cannot load code mods.
2. **Meanwhile, [my temporary build](https://github.com/leleletus/nx2-flow/releases/tag/v0.9.2-open-prs-20261225)**: nx2-flow's own code with those four pull requests already in. It is not official. The console tests below were made with it and the builds that led to it (its last change, which only adds lines to the log, has not been run on a console). Change to the official one when it is out.

### Also

- Many Edit songs take their dances from DLC 14, 15 and 33 to 37. Without those DLC the characters stand still or slide.
- Space: about 40 GB for everything, or 24 GB with `--no-opd` (without the pack of recorded hair and clothes movements).
- **Do not share the result.** Most of its authors ask for permission first. Share this program instead.

## Use

### Windows, nothing to install
Download the `.zip` of the [latest release](../../releases), unpack all of it and open `eden-to-switch.exe`. Python is already inside.

### Linux, nothing to install
Download the `.AppImage` of the [latest release](../../releases), make it executable (`chmod +x`, or in its properties) and open it. It needs glibc 2.35 or later (Ubuntu 22.04, Debian 12, Fedora 36, or newer).

### With Python (Windows, Linux, macOS)
1. Install [Python](https://www.python.org/downloads/) 3.9 or later. On Linux its window may be a package of its own (`python3-tk`, or `tk` in Arch).
2. Download this repository (*Code > Download ZIP*) and unpack it.
3. Windows: double click on `eden_to_switch.bat`. Linux and macOS: `./eden_to_switch.sh`

There are no packages to install: `requirements.txt` is empty on purpose, and no virtual environment is needed. Two other programs are only for special cases: 7-Zip for a mod that comes as .rar or .7z, and ffmpeg for a pack with H.264 movies (Eden Project's are VP9).

A window opens. Without a screen, or with `--text`, it asks the same in the terminal. When it ends, read `READ_ME.txt` in the result: it says what to copy and where.

Or without questions:

```
eden_to_switch.py --eden "…/mods" --out my_mod --console 2 --future-tone --sega-voice
```

| Option | What it does |
|---|---|
| `--console 1\|2\|both` | which console |
| `--packs a,b,c` | only those packs (`--list` shows them) |
| `--dlc all\|none\|1,2,33` | the DLC you have (the end of the title id: `…B001` is 1) |
| `--future-tone` | downloads the Future Tone shaders by LegoSuperMarioSonicMoon |
| `--sega-voice` | downloads the SEGA logo with its voice by SuperOkazaki |
| `--bot` | adds the bot: ZR makes the game play by itself (off if you do not ask for it) |
| `--lyrics english\|romaji\|japanese` | the lyrics shown: as they are sung, in Latin letters (`romaji`, what you get if you do not choose), the English translation (as on the PC), or Japanese |
| `--text` | asks in the terminal, without the window |
| `--search "words"` | looks for mods in GameBanana |
| `--extra gb:497110` | adds a mod from GameBanana (also its address, a folder or a .zip) |
| `--add-voice "1013\|file.ogg\|TET\|My cover"` | adds a voice to a song: number, .ogg (44100 Hz, aligned with the song), singer, name |
| `--link` | does not copy the files that stay the same (same disk; do not edit the result) |

### Copying it to the SD card
The result has a folder for each console, laid out as the card is. `READ_ME.txt`, next to it, has these steps with your own names filled in.

- **Switch 2:** copy what is inside `switch2_sd` to the root of the card and join the folders. Then leave these lines in `nx2-flow/01001cc00fa1a000/game.cfg`, one of each (`modson` as `READ_ME.txt` gives it):
  ```
  modson=eden_pc|miku_plugin|...
  sdcard=on
  refresh=60
  ```
  Put the game in `/nx2-flow/games/` and start it from nx2-flow with the **game loader** (the default).
- **Switch 1:** copy what is inside `switch1_sd` to the root of the card and start the game with Atmosphère.

By cable, use an MTP program or a card reader. Copying the packs takes a while: they are thousands of files.

Mods are always downloaded from their own page, and their author and credits are written in your `CREDITS.txt`. If a mod brings another voice for a song that already has several, all of them are kept.

## In the game

In the song list, **L3** changes the Future Tone look. Voices: *Change Vocals* in the song's options.

On a Switch 2 everything is drawn at 1080p. On a Switch 1 the game lowers its resolution as always, and the Future Tone look draws its 3D at 75 % (`res_scaler` in `config.toml`).
- **Mix Mode** only lists the songs that have notes for it: the game's own and its DLC's. The PC game has no Mix Mode, so no PC pack has them.
- **At the start** each press of a button ends one part, and its voice: Eden Project's page, then SEGA's logo, then the opening movie. The third one leaves you at the title. Eden Project's page ends in white and goes down to black before SEGA's logo comes up.
- **Lyrics**: they are shown as they are sung, in Latin letters (romaji), as the Switch game does with its own. Eden Project on the PC shows them translated into English. On a Switch 2 the result has two small mods, `lyrics_english` and `lyrics_japanese`: turn one on in nx2-flow (the game's options > *Mods*) to see those, and off to go back to romaji. On a Switch 1 choose them when converting (`--lyrics`).
- Melt -F2nd edition- is song 701 on the PC, a number the Switch game uses for Mix Mode's tutorial. Here it is 696, so both work.

## What has been tested

| | |
|---|---|
| Switch 2 (firmware 23.0.1, nx2-flow's game loader, started over a Switch 1 game) | On the console: 1080p at 60 fps, docked and handheld; Future Tone look; bot; the start and its three presses; lyrics in romaji, English and Japanese, and both mods of lyrics on at once; the plugin turned off with its patch left on; Mix Mode and its tutorial; about a dozen songs of the packs, among them *World's End Dance Hall -F edition-* from start to end |
| Every song of Eden Project 5.6 | In an emulator, sped up, with the bot: the 238 songs, each in its highest difficulty, play to the end. Not all of them on the console |
| Switch 1 | In an emulator only. **Nobody has tried it on a real one yet** |
| The program | Linux (Python and AppImage), and Windows' `.exe` under Wine. **Not on a real Windows, nor on macOS** |
| Not tested | 120 fps, two mods with code at once on the console, packs other than Eden Project 5.6 beyond a few mods |

## Questions

**Why does Switch 2 need a special nx2-flow?** The plugin that loads PC packs is code, not only files. It needs a loader that:
1. loads code mods (`modsets/<name>/exefs/subsdk9`): [nx2-flow #177](https://github.com/Olmectron/nx2-flow/pull/177);
2. lets them read the game's own folder on the card (`sdcard=on`, [#184](https://github.com/Olmectron/nx2-flow/pull/184)): the plugin keeps its settings and the scores of the added songs there, and opens the movies by their place on the card;
3. lets the game catch its own C++ errors ([#185](https://github.com/Olmectron/nx2-flow/pull/185)). Without that, *World's End Dance Hall -F edition-* closes the game. *Quirky Medley - Giga-Remix* and *Love Song* cause the same error.

#177 is already in nx2-flow's code, but was added after 0.9.2 came out. The other two are waiting for its author.

**Mods that only change files (textures, sounds) worked without that. Why?** The loader itself gives the game the changed file. No code of the mod runs, so it never asks for the card.

**Do I need the lyrics in English?** No. The songs work the same with any of them. With *romaji* you see what is sung, to sing along: 344 of the 400 songs with lyrics in Eden Project 5.6 have it. The other 56 stay in English, because Eden brings no such lines for them. Nothing is translated or made up: songs sung in English (*Highlight*), Korean (*Love cell*) or Tagalog (*Nakakapagpabagabag*) show that language, in Latin letters. The Japanese ones are there for all 400.

**What if I turn on both mods of lyrics?** Nothing breaks: nx2-flow uses the lower one of the list, and only that one. Without Eden Project's mod on, they do nothing.

**What if I turn on two mods with code (`exefs/subsdk9`)?** Only the later one of the list is loaded. With [#187](https://github.com/Olmectron/nx2-flow/pull/187), nx2-flow also leaves out the other one's patch and says so in `log.txt`. Without it, both patches stay on and the game may close: turn one mod off, with its patch, and it starts again. Nothing is damaged.

**How do I turn Eden Project off for a while?** Turn off `eden_pc` and `miku_plugin` in *Mods*. With [#187](https://github.com/Olmectron/nx2-flow/pull/187) that is all. Without it, turn off the patch `miku_plugin` too, or the game closes as it starts. Nothing is damaged, as nothing is written to the game.

**The game closed. What do I send?** `nx2-flow/01001cc00fa1a000/log.txt` and `crash.txt`, before starting the game again. They say which mods and patches were on, and what was left out and why.

**What is the bot?** A key that makes the game play by itself, to watch the videos. It is **off** unless you choose it when converting, and then nothing in the game mentions it. Its scores, points and Player Rank are never saved. To change it later: `bot_play` in `MikuMikuSwitchPlugin/config.toml`.

**Does the Future Tone look need the bot?** No. They are two separate options.

**A song is missing.** The program lists the songs it leaves out and the DLC they need. Songs without notes in a difficulty do not appear in that difficulty.

**The characters stand still or slide.** Their dances are in DLC 14, 15 and 33 to 37.

**Why are Eden's songs not in Mix Mode?** The PC game has no Mix Mode, so its packs have no notes for it. The rhythm could be taken from the usual charts, but the left and right movements have to be designed. The game's own songs have both kinds, to compare (`rom/script` and `rom_switch/rom/script/mixmode`). If you want to try, you are welcome.

**Blue Zenith only shows a light. Is it broken?** No. It is like that on the PC.

**It stopped halfway.** Run it again with the same folder: it goes on with what is missing.

**Windows warns about the program.** It is not signed. You can use it with Python instead: the source is this repository.

**Does it change my PC game?** No, it only reads it.

**Can I share the result?** No. Share this program.

## Building it

- **The program** needs no building: it is Python.
- **AppImage**: `tools/build_appimage.sh 1.0.0`, with podman or docker.
- **Windows `.exe`**: `tools/build_windows.sh 1.0.0`, on Linux with Wine; how is written at its top. On Windows, `pyinstaller` with the same options does it.
- **The plugin** (`plugin/`): its code, and how to build it, are in [MikuMikuSwitchPlugin, branch `nx2-flow`](https://github.com/leleletus/MikuMikuSwitchPlugin/tree/nx2-flow). `subsdk9` is the plugin; on a Switch 2 the `.ips` is its other half, and the two must be of the same build.

## Credits and licence

**[CREDITS.md](CREDITS.md): please read it.** Almost all the work is theirs. The program and the plugin are GPL-2.0.

---

# eden-to-switch (español)

Convierte la carpeta de PC de **Eden Project** (y otros packs de canciones de *Hatsune Miku: Project DIVA Mega Mix+*) en un mod para el juego de Switch, *Project DIVA Mega Mix*:

- **Switch 1**, con Atmosphère.
- **Switch 2**, con [nx2-flow](https://github.com/Olmectron/nx2-flow).

Cambia lo que el juego de Switch lee de otra forma: los vídeos (de USM a MP4, sin recomprimir), las letras que en PC dibuja una DLL y la pantalla de inicio de Eden Project con su voz. Deja fuera las canciones cuyos archivos van en un DLC que no tienes, y te dice en cuál.

## Antes de empezar

- **Aquí no va nada del juego ni de Eden Project.** Necesitas tu propio juego (`01001CC00FA1A000`, versión 1.0.6) y tu propia descarga de [Eden Project](https://gamebanana.com/mods/405848).
- Tu consola ya tiene que poder usar homebrew. Eso tiene sus riesgos, y son tuyos. No te conectes a internet con mods, y antes copia tu partida.

| | Switch 2 | Switch 1 |
|---|---|---|
| Sistema | uno que admita [kaiHEN](https://ouncebrew.github.io/kaihensite/) `20261201` o posterior (probado: 23.0.1) | cualquiera con [Atmosphère](https://github.com/Atmosphere-NX/Atmosphere) |
| Cargador | **nx2-flow posterior a la 0.9.2** (mira abajo) | el propio Atmosphère |
| Juego | *Project DIVA Mega Mix* `01001CC00FA1A000`, actualización 1.0.6, volcado por ti (`.nsp`, `.xci` o `.nup`) | el mismo, instalado |
| Además | los [módulos de Switch](https://github.com/Olmectron/nx2-flow/blob/main/docs/wiki/Switch-modules.md) de nx2-flow, que él mismo saca una vez de tu consola | |
| Probado en una consola de verdad | **Sí** | **No, solo en un emulador.** Si lo pruebas, cuéntalo |

### Qué nx2-flow usar (Switch 2)

Cualquiera de estos dos:

1. **El oficial**, de las [versiones de Olmectron](https://github.com/Olmectron/nx2-flow/releases), en cuanto haya una **posterior a la 0.9.2** que traiga el [#184](https://github.com/Olmectron/nx2-flow/pull/184) y el [#185](https://github.com/Olmectron/nx2-flow/pull/185) (el [#186](https://github.com/Olmectron/nx2-flow/pull/186) y el [#187](https://github.com/Olmectron/nx2-flow/pull/187) son recomendables). Lo dirán sus notas. **A 25 de diciembre de 2026 todavía no hay ninguna**: la 0.9.2 no carga mods de código.
2. **Mientras tanto, [mi compilación temporal](https://github.com/leleletus/nx2-flow/releases/tag/v0.9.2-open-prs-20261225)**: el código del propio nx2-flow con esos cuatro pull requests ya incluidos. No es oficial. Las pruebas en consola de más abajo se hicieron con ella y con las que llevaron a ella (su último cambio, que solo añade líneas al log, no se ha ejecutado en una consola). Cámbiala por la oficial cuando salga.

### Además

- Muchas canciones Edit usan los bailes de los DLC 14, 15 y del 33 al 37. Sin ellos, los personajes se quedan quietos o se deslizan.
- Espacio: unos 40 GB con todo, o 24 GB con `--no-opd` (sin el pack de movimientos grabados del pelo y la ropa).
- **No compartas el resultado.** La mayoría de sus autores pide permiso antes. Comparte este programa.

## Uso

### Windows, sin instalar nada
Descarga el `.zip` de la [última versión](../../releases), descomprímelo entero y abre `eden-to-switch.exe`. Ya lleva Python dentro.

### Linux, sin instalar nada
Descarga el `.AppImage` de la [última versión](../../releases), dale permiso de ejecución (`chmod +x`, o en sus propiedades) y ábrelo. Necesita glibc 2.35 o posterior (Ubuntu 22.04, Debian 12, Fedora 36 o más nuevos).

### Con Python (Windows, Linux, macOS)
1. Instala [Python](https://www.python.org/downloads/) 3.9 o posterior. En Linux su ventana puede ir en un paquete aparte (`python3-tk`, o `tk` en Arch).
2. Descarga este repositorio (*Code > Download ZIP*) y descomprímelo.
3. Windows: doble clic en `eden_to_switch.bat`. Linux y macOS: `./eden_to_switch.sh`

No hay paquetes que instalar: `requirements.txt` está vacío a propósito, y no hace falta un entorno virtual. Otros dos programas son solo para casos especiales: 7-Zip si un mod viene en .rar o .7z, y ffmpeg si un pack trae vídeos H.264 (los de Eden Project son VP9).

Se abre una ventana. Si no hay pantalla, o con `--text`, pregunta lo mismo en la terminal. Al acabar, lee el `LEEME.txt` del resultado: dice qué copiar y dónde. Las opciones para usarlo sin preguntas son las de la tabla de arriba.

### Copiarlo a la SD
El resultado trae una carpeta por consola, ordenada como la tarjeta. El `LEEME.txt` que va al lado tiene estos pasos con tus nombres ya puestos.

- **Switch 2:** copia lo que hay dentro de `switch2_sd` a la raíz de la tarjeta y junta las carpetas. Después deja estas líneas en `nx2-flow/01001cc00fa1a000/game.cfg`, una de cada (`modson` como lo da el `LEEME.txt`):
  ```
  modson=eden_pc|miku_plugin|...
  sdcard=on
  refresh=60
  ```
  Pon el juego en `/nx2-flow/games/` y ábrelo desde nx2-flow con el **game loader** (el que viene por defecto).
- **Switch 1:** copia lo que hay dentro de `switch1_sd` a la raíz de la tarjeta y abre el juego con Atmosphère.

Por cable, usa un programa MTP o un lector de tarjetas. Copiar los packs tarda: son miles de archivos.

Los mods se descargan siempre de su propia página, y su autor y sus créditos quedan escritos en tu `CREDITS.txt`. Si un mod trae otra voz para una canción que ya tiene varias, se conservan todas.

## En el juego

En la lista de canciones, **L3** cambia el aspecto Future Tone. Las voces están en *Change Vocals*, en las opciones de la canción.

En una Switch 2 todo se dibuja a 1080p. En una Switch 1 el juego baja su resolución como siempre, y el aspecto Future Tone dibuja su 3D al 75 % (`res_scaler` en `config.toml`).
- **Mix Mode** solo enseña las canciones que tienen notas para él: las del juego y sus DLC. El juego de PC no tiene Mix Mode, así que ningún pack de PC las trae.
- **Al empezar**, cada pulsación acaba una parte y corta su voz: la pantalla de Eden Project, luego el logo de SEGA y luego el vídeo de apertura. Con la tercera llegas al título. La pantalla de Eden Project acaba en blanco y baja a negro antes de que salga SEGA.
- **Letras**: salen como se cantan, en nuestro alfabeto (romaji), igual que hace el juego de Switch con las suyas. En PC, Eden Project las enseña traducidas al inglés. En una Switch 2 el resultado trae dos mods pequeños, `lyrics_english` y `lyrics_japanese`: activa uno en nx2-flow (opciones del juego > *Mods*) para verlas así, y apágalo para volver al romaji. En una Switch 1 se eligen al convertir (`--lyrics`).
- Melt -F2nd edition- es la canción 701 en PC, un número que el juego de Switch usa para el tutorial de Mix Mode. Aquí es la 696, y funcionan las dos cosas.

## Qué está probado

| | |
|---|---|
| Switch 2 (firmware 23.0.1, el game loader de nx2-flow, abierto sobre un juego de Switch 1) | En la consola: 1080p a 60 fps, en el dock y en portátil; aspecto Future Tone; bot; el inicio y sus tres pulsaciones; letras en romaji, inglés y japonés, y los dos mods de letras a la vez; el plugin apagado con su parche puesto; Mix Mode y su tutorial; alrededor de una docena de canciones de los packs, entre ellas *World's End Dance Hall -F edition-* de principio a fin |
| Todas las canciones de Eden Project 5.6 | En un emulador, acelerado y con el bot: las 238 canciones, cada una en su dificultad más alta, llegan al final. En la consola no se han probado todas |
| Switch 1 | Solo en un emulador. **Nadie lo ha probado aún en una de verdad** |
| El programa | Linux (Python y AppImage), y el `.exe` de Windows con Wine. **Ni en un Windows de verdad ni en macOS** |
| Sin probar | 120 fps, dos mods con código a la vez en la consola, y otros packs que no sean Eden Project 5.6, salvo unos pocos mods |

## Preguntas

**¿Por qué la Switch 2 necesita un nx2-flow especial?** El plugin que carga los packs de PC es código, no solo archivos. Necesita un cargador que:
1. cargue mods de código (`modsets/<nombre>/exefs/subsdk9`): [nx2-flow #177](https://github.com/Olmectron/nx2-flow/pull/177);
2. les deje leer la carpeta del propio juego en la SD (`sdcard=on`, [#184](https://github.com/Olmectron/nx2-flow/pull/184)): ahí guarda el plugin sus ajustes y las puntuaciones de las canciones añadidas, y abre los vídeos por su sitio en la tarjeta;
3. deje que el juego atrape sus propios errores de C++ ([#185](https://github.com/Olmectron/nx2-flow/pull/185)). Sin eso, *World's End Dance Hall -F edition-* cierra el juego. *Quirky Medley - Giga-Remix* y *Love Song* causan el mismo error.

El #177 ya está en el código de nx2-flow, pero entró después de salir la 0.9.2. Los otros dos esperan a su autor.

**Los mods que solo cambian archivos (texturas, sonidos) funcionaban sin eso. ¿Por qué?** Porque es el propio cargador el que le da al juego el archivo cambiado. No corre código del mod, así que nadie pide la tarjeta.

**¿Hacen falta las letras en inglés?** No. Las canciones funcionan igual con cualquiera. Con *romaji* ves lo que se canta, para cantarla: lo tienen 344 de las 400 canciones con letra de Eden Project 5.6. Las otras 56 se quedan en inglés, porque Eden no trae esas líneas. No se traduce ni se inventa nada: las que se cantan en inglés (*Highlight*), coreano (*Love cell*) o tagalo (*Nakakapagpabagabag*) salen en ese idioma, con letras latinas. En japonés están las 400.

**¿Y si enciendo los dos mods de letras?** No se rompe nada: nx2-flow usa el que está más abajo en la lista, y solo ese. Sin el mod de Eden Project encendido, no hacen nada.

**¿Y si enciendo dos mods con código (`exefs/subsdk9`)?** Solo se carga el que está más abajo en la lista. Con el [#187](https://github.com/Olmectron/nx2-flow/pull/187), nx2-flow deja fuera también el parche del otro y lo dice en `log.txt`. Sin él, los dos parches siguen puestos y el juego se puede cerrar: apaga uno de los mods, con su parche, y vuelve a abrir. No se daña nada.

**¿Cómo apago Eden Project por un tiempo?** Apaga `eden_pc` y `miku_plugin` en *Mods*. Con el [#187](https://github.com/Olmectron/nx2-flow/pull/187) no hace falta más. Sin él, apaga también el parche `miku_plugin`, o el juego se cerrará al empezar. No se daña nada, porque en el juego no se escribe nada.

**Se cerró el juego. ¿Qué envío?** `nx2-flow/01001cc00fa1a000/log.txt` y `crash.txt`, antes de volver a abrir el juego. Dicen qué mods y parches estaban puestos, y qué se dejó fuera y por qué.

**¿Qué es el bot?** Una tecla para que el juego toque solo y puedas ver los vídeos. Está **apagado** si no lo eliges al convertir, y entonces nada en el juego lo menciona. Nunca guarda puntuaciones ni puntos, ni sube el Player Rank. Para cambiarlo después: `bot_play`, en `MikuMikuSwitchPlugin/config.toml`.

**¿El aspecto Future Tone necesita el bot?** No. Son dos opciones separadas.

**Falta una canción.** El programa enseña las canciones que deja fuera y el DLC que necesitan. Una canción sin notas en una dificultad no sale en esa dificultad.

**Los personajes se quedan quietos o se deslizan.** Sus bailes van en los DLC 14, 15 y del 33 al 37.

**¿Por qué las canciones de Eden no salen en Mix Mode?** El juego de PC no tiene Mix Mode, así que sus packs no traen notas para él. El ritmo se podría sacar de las notas normales, pero los movimientos a izquierda y derecha hay que diseñarlos. Las canciones del juego traen los dos tipos, para comparar (`rom/script` y `rom_switch/rom/script/mixmode`). Si alguien quiere intentarlo, adelante.

**Blue Zenith solo enseña una luz. ¿Está rota?** No. En PC es igual.

**Se paró a la mitad.** Vuelve a lanzarlo con la misma carpeta: sigue con lo que falta.

**Windows avisa sobre el programa.** No está firmado. También puedes usarlo con Python: el código es este repositorio.

**¿Cambia mi juego de PC?** No, solo lo lee.

**¿Puedo compartir el resultado?** No. Comparte este programa.

## Cómo se compila

- **El programa** no se compila: es Python.
- **AppImage**: `tools/build_appimage.sh 1.0.0`, con podman o docker.
- **El `.exe` de Windows**: `tools/build_windows.sh 1.0.0`, en Linux con Wine; al principio del archivo dice cómo. En Windows lo hace `pyinstaller` con las mismas opciones.
- **El plugin** (`plugin/`): su código, y cómo se compila, están en [MikuMikuSwitchPlugin, rama `nx2-flow`](https://github.com/leleletus/MikuMikuSwitchPlugin/tree/nx2-flow). `subsdk9` es el plugin; en Switch 2 el `.ips` es su otra mitad, y los dos tienen que ser de la misma compilación.

## Créditos y licencia

**[CREDITS.md](CREDITS.md): léelo, por favor.** Casi todo el trabajo es suyo. El programa y el plugin son GPL-2.0.
