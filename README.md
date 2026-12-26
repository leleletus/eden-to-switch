# eden-to-switch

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

In the song list, **L3** changes the Future Tone look; the customization menu follows it, pictures included (the menu, tested in an emulator). Voices: *Change Vocals* in the song's options.

On a Switch 2 everything is drawn at 1080p. On a Switch 1 the game lowers its resolution as always, and the Future Tone look draws its 3D at 75 % (`res_scaler` in `config.toml`).
- **Mix Mode** only lists the songs that have notes for it: the game's own and its DLC's. The PC game has no Mix Mode, so no PC pack has them.
- **At the start** each press of a button ends one part, and its voice: Eden Project's page, then SEGA's logo, then the opening movie. The third one leaves you at the title. Eden Project's page ends in white and goes down to black before SEGA's logo comes up.
- **Lyrics**: they are shown as they are sung, in Latin letters (romaji), as the Switch game does with its own. Eden Project on the PC shows them translated into English. On a Switch 2 the result has two small mods, `lyrics_english` and `lyrics_japanese`: turn one on in nx2-flow (the game's options > *Mods*) to see those, and off to go back to romaji. On a Switch 1 choose them when converting (`--lyrics`). Lines too long for the game, which cuts them at 75 bytes, are shown whole and narrowed to fit the screen (tested in an emulator).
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
- **AppImage**: `tools/build_appimage.sh 1.1.0`, with podman or docker.
- **Windows `.exe`**: `tools/build_windows.sh 1.1.0`, on Linux with Wine; how is written at its top. On Windows, `pyinstaller` with the same options does it.
- **The plugin** (`plugin/`): its code, and how to build it, are in [MikuMikuSwitchPlugin, branch `nx2-flow`](https://github.com/leleletus/MikuMikuSwitchPlugin/tree/nx2-flow). `subsdk9` is the plugin; on a Switch 2 the `.ips` is its other half, and the two must be of the same build.

## Credits and licence

**[CREDITS.md](CREDITS.md): please read it.** Almost all the work is theirs. The program and the plugin are GPL-2.0.

---

[Leer en español](README.es.md)
