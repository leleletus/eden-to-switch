# eden-to-switch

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

En la lista de canciones, **L3** cambia el aspecto Future Tone; el menú de personalización lo sigue, imágenes incluidas (el menú, probado en un emulador). Las voces están en *Change Vocals*, en las opciones de la canción.

En una Switch 2 todo se dibuja a 1080p. En una Switch 1 el juego baja su resolución como siempre, y el aspecto Future Tone dibuja su 3D al 75 % (`res_scaler` en `config.toml`).
- **Mix Mode** solo enseña las canciones que tienen notas para él: las del juego y sus DLC. El juego de PC no tiene Mix Mode, así que ningún pack de PC las trae.
- **Al empezar**, cada pulsación acaba una parte y corta su voz: la pantalla de Eden Project, luego el logo de SEGA y luego el vídeo de apertura. Con la tercera llegas al título. La pantalla de Eden Project acaba en blanco y baja a negro antes de que salga SEGA.
- **Letras**: salen como se cantan, en nuestro alfabeto (romaji), igual que hace el juego de Switch con las suyas. En PC, Eden Project las enseña traducidas al inglés. En una Switch 2 el resultado trae dos mods pequeños, `lyrics_english` y `lyrics_japanese`: activa uno en nx2-flow (opciones del juego > *Mods*) para verlas así, y apágalo para volver al romaji. En una Switch 1 se eligen al convertir (`--lyrics`). Las líneas demasiado largas para el juego, que las corta a los 75 bytes, salen enteras y se estrechan para que quepan (probado en un emulador).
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
- **AppImage**: `tools/build_appimage.sh 1.1.0`, con podman o docker.
- **El `.exe` de Windows**: `tools/build_windows.sh 1.1.0`, en Linux con Wine; al principio del archivo dice cómo. En Windows lo hace `pyinstaller` con las mismas opciones.
- **El plugin** (`plugin/`): su código, y cómo se compila, están en [MikuMikuSwitchPlugin, rama `nx2-flow`](https://github.com/leleletus/MikuMikuSwitchPlugin/tree/nx2-flow). `subsdk9` es el plugin; en Switch 2 el `.ips` es su otra mitad, y los dos tienen que ser de la misma compilación.

## Créditos y licencia

**[CREDITS.md](CREDITS.md): léelo, por favor.** Casi todo el trabajo es suyo. El programa y el plugin son GPL-2.0.

---

[Read in English](README.md)
