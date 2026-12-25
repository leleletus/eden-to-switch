"""Eden Project's Core (and its patch for Melt) bring whole copies of three of the PC game's lists, and a whole copy takes the place of the
Switch game's own. To make room for their song 701 they gave the tutorial's things there other numbers (996 and 999), so the Switch lost the
stage and the board of Mix Mode's tutorial, and also the few parts that only its own list has (a piece of Meiko's, some of "Gaikotsu Gakudan
to Riria"). The copies of objects and effects add nothing of their own, so they are left out; the one of scenes does (it stays, and gets the
tutorial's scenes back)."""
import os
from .lang import L

MOVED = {'rom/objset/obj_db.bin': b'STGPV996S01', 'rom/auth_3d/auth_3d_db.bin': b'CAMPV999_BASE'}   # what tells their copies
# the 13 scenes of Mix Mode's tutorial: the layer behind the notes (and before them), and the frame its board starts at
SCENES = [('pt01_c01_bg_eff', '', 0), ('pt01_c02_bg_eff', '', -1), ('pt01_c03_bg_eff', '', -1), ('pt01_c03_bg_eff2', '', -1), ('pt01_c04_bg_eff_mix', '', -1),
    ('pt01_c05_bg_eff_mix', '', -1), ('pt01_c07_bg_eff_mix', '', -1), ('pt01_c08_bg_eff_mix', '', -1), ('pt01_c09_bg_eff_mix', '', -1),
    ('pt01_c31_bg_eff', 'pt01_c31_front_eff_mix', -1), ('pt01_c32_bg_eff', 'pt01_c31_front_eff_mix', -1), ('pt01_c33_bg_eff', '', -1), ('pt01_c34_bg_eff', '', -5)]

def tutorial():
    r = []
    for i, (low, front, frame) in enumerate(SCENES, 1):
        r += [f'{i:02}.aet_back=bg_all'] + ([f'{i:02}.aet_front={front}'] if front else []) + [f'{i:02}.{x}' for x in (f'aet_front_low={low}', f'auth_3d_frame_list.0={frame}',
            'auth_3d_frame_list.length=1', 'auth_3d_list.0=STGPV701HRC_HACHUNE_01', 'auth_3d_list.length=1', 'stage=STGPV701S01')]
    return [f'pv_701.field.{x}'.encode() for x in r + [f'length={len(SCENES)}']]

def with_tutorial(data):
    """the list of scenes with the tutorial's in their place, or None if they are there"""
    if b'pv_701.field.' in data: return None
    end = b'\r\n' if b'\r\n' in data else b'\n'; lines = data.split(b'\n')
    at = next((i for i, x in enumerate(lines) if x.startswith(b'pv_') and x[3:6].isdigit() and int(x[3:6]) > 701), len(lines) - (not lines[-1]))
    if at and not lines[at - 1].endswith(end[:-1]): lines[at - 1] += end[:-1]
    return b'\n'.join(lines[:at] + [x + end[:-1] for x in tutorial()] + lines[at:])

def apply(folder, say=print):
    """in all the packs of a folder: how many lists were left out and mended"""
    out = mended = 0
    for name in sorted(os.listdir(folder)):
        for rel, mark in MOVED.items():
            p = os.path.join(folder, name, *rel.split('/'))
            if os.path.isfile(p) and mark in open(p, 'rb').read(): os.remove(p); out += 1
        p = os.path.join(folder, name, 'rom', 'pv_field.txt')
        if os.path.isfile(p) and (data := with_tutorial(open(p, 'rb').read())):
            with open(p + '.new', 'wb') as f: f.write(data)   # (a new file: the old one may be another name of the PC's)
            os.replace(p + '.new', p); mended += 1
    if out or mended: say(L(f"  whole copies of the PC's lists: {out} left out (the Switch's are fuller), {mended} with the tutorial's scenes back",
                            f'  copias enteras de listas de PC: {out} fuera (las de la Switch traen más), {mended} con las escenas del tutorial de vuelta'))
    return out, mended
