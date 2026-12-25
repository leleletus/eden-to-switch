"""Eden Project's own start screen. Its spr_nswgam_adv.farc is made for the PC game, whose list of start pictures has one more (39SLOGO2,
the "MEGA MIX+" logo): without it every picture is where the Switch game looks for it. start_page.txt asks the plugin to show it, in the place of the notice,
and to put the notice after the logos in the middle too: both pictures are larger than the Switch's."""
import os, struct
from . import farc
EXTRA = '39SLOGO2'
ASK = 'seconds=3.2\nsound=eden_project\nx=850\ny=350\n'

def convert(src, dst):
    (name, b), = farc.read(src).items()
    _, _, _, count, so, _, sn, sx = struct.unpack_from('<8I', b, 0)
    text = lambda o: b[o:b.index(0, o)].decode('latin1')
    names = [text(struct.unpack_from('<I', b, sn + 4 * i)[0]) for i in range(count)]
    if EXTRA not in names: raise ValueError('not the start pictures of the PC game')
    k = names.index(EXTRA); b = bytearray(b)
    for base, size in ((so, 40), (sn, 4), (sx, 8)):   # (the pictures, their names, their screen modes: one entry less)
        b[base + size * k:base + size * (count - 1)] = b[base + size * (k + 1):base + size * count]
    struct.pack_into('<I', b, 12, count - 1)
    if os.path.lexists(dst): os.remove(dst)
    farc.write_one(dst, name, bytes(b))
