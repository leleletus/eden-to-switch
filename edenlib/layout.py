"""Where everything goes on each console's SD card, and the plugin's settings."""
import os, re, shutil
from . import packs
from .lang import L
ID = '01001CC00FA1A000'; BUILD = '179265BD41F7781DAC979E77702011241B442BA1'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the first one that has a file or a song gives it
FIRST = ('AddedVoices',); EDEN = ('EdenProject_Core', 'EdenRockPack', 'EdenF2ndPack', 'CustomizationPoses')

class Console:
    def __init__(self, number, out):
        self.number = number; self.sd = os.path.join(out, f'switch{number}_sd'); self.sets = []
        self.home = os.path.join(self.sd, 'atmosphere', 'contents', ID) if number == 1 else os.path.join(self.sd, 'nx2-flow', ID.lower())
        # (nx2-flow with sdcard=on gives the game its own folder as its card)
        self.settings = os.path.join(self.sd if number == 1 else self.home, 'MikuMikuSwitchPlugin', 'config.toml')
        self.packs = os.path.join(self.home, 'romfs', 'mods') if number == 1 else os.path.join(self.set('eden_pc'), 'mods')
    def clear(self):
        """what an earlier run made, but the packs (which take the longest, and are only brought up to date)"""
        top = self.sd
        while os.path.isdir(top) and top != self.packs:
            down = os.path.join(top, os.path.relpath(self.packs, top).split(os.sep)[0])
            for n in os.listdir(top):
                p = os.path.join(top, n)
                if p != down: shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
            top = down
    def set(self, name):
        if name not in self.sets: self.sets.append(name)
        return os.path.join(self.home, 'modsets', name)
    def romfs(self, name): return os.path.join(self.home, 'romfs') if self.number == 1 else self.set(name)
    def ips(self, name): return os.path.join(self.sd, 'atmosphere', 'exefs_patches', name) if self.number == 1 else os.path.join(self.home, 'exefs_patches', name)
    def plugin(self):
        src = os.path.join(HERE, 'plugin', f'switch{self.number}')
        if not os.path.isfile(os.path.join(src, 'subsdk9')): raise ValueError(L(f'the plugin is missing: {src}', f'falta el plugin: {src}'))
        dst = os.path.join(self.home if self.number == 1 else self.set('miku_plugin'), 'exefs')
        for n in ('subsdk9', 'main.npdm') if self.number == 1 else ('subsdk9',): packs.put(os.path.join(src, n), os.path.join(dst, n))
        if self.number == 2: packs.put(os.path.join(src, BUILD + '.ips'), os.path.join(self.ips('miku_plugin'), BUILD + '.ips'))
    def config(self, more=(), bot=False):
        """the settings: a Switch 2 draws everything at 1080p; a Switch 1 keeps what the game does, and draws Future Tone's 3D smaller"""
        names = sorted(n for n in os.listdir(self.packs) if os.path.isdir(os.path.join(self.packs, n))) if os.path.isdir(self.packs) else []
        order = [n for n in dict.fromkeys((*FIRST, *more, *EDEN, *names)) if n in names]
        text = open(os.path.join(HERE, 'plugin', 'config.toml'), encoding='utf-8').read()
        for key, value in dict(priority='[\n' + ''.join(f'    "{n}",\n' for n in order) + ']', game_res='"hdtv1080"' if self.number == 2 else '"default"',
                               res_scaler='1.0' if self.number == 2 else '0.75', full_resolution='true' if self.number == 2 else 'false', skip_notices='true', bot_play='true' if bot else 'false').items():
            text, n = re.subn(rf'(?m)^{key} = (\[[^\]]*\]|.*)$', lambda m: f'{key} = {value}', text)
            if n != 1: raise ValueError(f'config.toml: {key}')
        os.makedirs(os.path.dirname(self.settings), exist_ok=True); open(self.settings, 'w', encoding='utf-8', newline='\n').write(text)
        return order

def tree(src, dst, link=False):
    for p, rel in packs.files(src): packs.put(p, os.path.join(dst, *rel.split('/')), link)

def slug(name): return re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_')[:40] or 'mod'

def inside(folder, name):
    """what a mod brings: ([(pack, folder)], [folder laid over the game's files], [.ips])"""
    pk = {}; rom = []; ips = []; seen = set()
    for root, dirs, names in os.walk(folder):
        dirs.sort()
        if os.path.basename(root) == 'romfs':
            what = tuple(sorted(r for _, r in packs.files(root)))
            dirs.clear()
            if what in seen: continue   # (the same mod twice, for a console and for an emulator)
            seen.add(what); mods = os.path.join(root, 'mods')
            if os.path.isdir(mods): pk.update((n, os.path.join(mods, n)) for n in sorted(os.listdir(mods)) if packs.is_pack(os.path.join(mods, n)))
            if any(d != 'mods' for d in os.listdir(root)): rom.append(root)
        elif packs.is_pack(root): pk[os.path.basename(root) if root != folder else slug(name)] = root; dirs.clear()
        else: ips += [os.path.join(root, n) for n in names if n.lower().endswith('.ips') and n[:-4].upper() == BUILD]
    return list(pk.items()), rom, ips

def extra(console, name, folder, say=print):
    """puts a mod (unpacked) in its place; the names of the packs it adds"""
    pk, rom, ips = inside(folder, name); n = slug(name)
    if not (pk or rom or ips): raise ValueError(L(f'{name}: nothing in it that this program knows how to install', f'{name}: no trae nada que este programa sepa instalar'))
    for r in rom:
        for p, rel in packs.files(r):
            if not rel.startswith('mods/'): packs.put(p, os.path.join(console.romfs(n), *rel.split('/')))
    for p in ips: packs.put(p, os.path.join(console.ips(n), os.path.basename(p)))
    return pk
