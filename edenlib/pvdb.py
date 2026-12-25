"""Reads the songs of a pv_db (mod_pv_db.txt) and says which files each one needs to be played."""
import re
LEVELS = ('easy', 'normal', 'hard', 'extreme', 'encore')

def songs(text):
    """{id: {key: value}}"""
    out = {}
    for line in text.lstrip('\ufeff').splitlines():
        m = re.match(r'\s*pv_(\d+)\.([^=]+)=(.*)$', line)
        if m: out.setdefault(int(m[1]), {})[m[2].strip()] = m[3].strip()
    return out

def needs(s):
    """the charts (of the difficulties that count: below each one's length) and the sound of a song"""
    r = []
    for lv in LEVELS:
        try: n = int(s.get(f'difficulty.{lv}.length', '0'))
        except ValueError: n = 0
        r += [s[k] for k in (f'difficulty.{lv}.{i}.script_file_name' for i in range(n)) if s.get(k)]
    if s.get('song_file_name'): r.append(s['song_file_name'])
    return [x.replace('\\', '/').lower() for x in dict.fromkeys(r)]

# the songs of the Switch game (1.0.6, without DLC): their charts and sound are its own
SWITCH = frozenset((
    2, 5, 14, 28, 30, 32, 41, 42, 43, 44, 46, 47, 48, 49, 50, 58, 65, 66, 79, 82, 83, 87, 91, 94, 213, 218, 219, 220, 221, 222,
    226, 232, 239, 242, 243, 244, 246, 247, 248, 249, 250, 253, 254, 255, 257, 259, 261, 262, 263, 265, 266, 267, 268, 269, 270,
    271, 272, 273, 274, 275, 276, 277, 600, 601, 602, 603, 604, 607, 611, 612, 615, 616, 617, 619, 620, 621, 623, 625, 626, 628,
    630, 637, 638, 639, 642, 700, 701, 710, 722, 723, 724, 725, 726, 727, 728, 729, 730, 732, 733, 737, 738, 739, 740, 744, 832))

# the songs each DLC of the Switch game brings (its number is the end of its title id: 01001CC00FA1B001 is 1). 16 to 20 and 24
# have no songs (the unlock key, shirts and KEI)
DLC = {
    1: (22, 38, 96, 225), 2: (54, 57, 90, 241, 613, 734), 3: (55, 240, 251, 640, 731, 736), 4: (10, 53, 88, 89, 605, 624),
    5: (37, 56, 85, 227, 228, 435), 6: (45, 61, 81, 234, 608, 641), 7: (16, 40, 238, 609, 627, 629), 8: (1, 31, 92, 97, 202, 224, 278),
    9: (7, 51, 52, 93, 95, 212), 10: (8, 59, 86, 231, 279, 614, 631), 11: (12, 39, 60, 201, 280, 433, 610), 12: (9, 13, 62, 215, 260, 281, 622),
    13: (102, 103, 104), 14: (64, 208, 223, 236, 402, 403, 404, 420, 430, 432), 15: (3, 29, 84, 401, 405, 409, 415, 419, 431, 434),
    33: (6, 18, 20, 25, 34, 36, 214, 410, 426, 427, 428, 441), 34: (4, 23, 203, 204, 210, 408, 413, 416, 417, 418, 438),
    35: (11, 15, 21, 205, 412, 414, 422, 423, 425, 429), 36: (101, 206, 209, 233, 407, 411, 421, 442, 443, 618),
    37: (17, 24, 33, 35, 63, 211, 216, 235, 424, 436, 437, 439, 440)}
# the DLC with the dances of the Edit songs (mot_EDT, EDT2, EDTF1): without them those songs' characters stand still or slide
DANCES = (14, 15, 33, 34, 35, 36, 37)

def without(text, ids):
    """the same list without those songs"""
    return ''.join(l for l in text.splitlines(True) if not ((m := re.match(r'\s*#?pv_(\d+)\.', l)) and int(m[1]) in ids))
