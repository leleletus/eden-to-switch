"""GameBanana: looks for mods of the game, says who made them and downloads them from their own page (this program never carries them)."""
import hashlib, html, json, os, re, shutil, subprocess, urllib.parse, urllib.request, zipfile
API = 'https://gamebanana.com/apiv11'; AGENT = {'User-Agent': 'eden-to-switch/1.0'}
GAMES = {16522: 'Mega Mix+', 7886: "Mega39's / Mega Mix"}

def _get(url, wait=30):
    if not url.startswith('https://gamebanana.com/'): raise ValueError('not a GameBanana address')
    return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=wait)
def _json(path): return json.load(_get(API + path))

def search(words, pages=1):
    """[(id, name, author, game)]"""
    r = []
    for g in GAMES:
        for n in range(1, pages + 1):
            d = _json('/Util/Search/Results?' + urllib.parse.urlencode({'_sSearchString': words, '_sModelName': 'Mod', '_idGameRow': g, '_nPage': n}))
            r += [(x['_idRow'], x['_sName'], (x.get('_aSubmitter') or {}).get('_sName', '?'), GAMES[g]) for x in d.get('_aRecords', []) if x.get('_bHasFiles')]
            if d['_aMetadata'].get('_bIsComplete', True): break
    return r

def page(ident, kind='Mod'):
    """what the page says: name, address, author, credits, licence, files"""
    d = _json(f'/{kind}/{int(ident)}/ProfilePage')
    if d.get('_sErrorCode'): raise ValueError(f'GameBanana: {d.get("_sErrorMessage")}')
    credits = [(g.get('_sGroupName') or 'Credits', [a['_sName'] + (f' ({a["_sRole"].strip()})' if a.get('_sRole') else '') for a in g.get('_aAuthors', [])]) for g in d.get('_aCredits', [])]
    return dict(id=int(ident), kind=kind, name=html.unescape(d['_sName']), url=d['_sProfileUrl'], author=d['_aSubmitter']['_sName'], credits=credits,
                licence=re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', html.unescape(d.get('_sLicense') or ''))).strip(), ask=(d.get('_aLicenseChecklist') or {}).get('ask', []),
                files=[dict(name=f['_sFile'], size=f['_nFilesize'], md5=f['_sMd5Checksum'], url=f['_sDownloadUrl'], about=f.get('_sDescription') or '') for f in d.get('_aFiles', [])])

def credit(p):
    """the lines for the credits file"""
    r = [f'{p["name"]}, by {p["author"]}', f'  {p["url"]}'] + [f'  {g}: {", ".join(a)}' for g, a in p['credits']]
    return '\n'.join(r + ([f'  {p["licence"]}'] if p['licence'] else []))

def download(f, folder):
    """the file, checked with the sum its page gives"""
    os.makedirs(folder, exist_ok=True); dst = os.path.join(folder, re.sub(r'[^\w.\-]', '_', f['name'])); md5 = lambda: hashlib.md5(open(dst, 'rb').read()).hexdigest()
    if not (os.path.exists(dst) and md5() == f['md5']):
        with _get(f['url'], 120) as r, open(dst, 'wb') as o: shutil.copyfileobj(r, o)
        if md5() != f['md5']: os.remove(dst); raise ValueError(f'{f["name"]}: the download is damaged')
    return dst

def unpack(path, folder):
    """into a new folder; nothing may land outside it"""
    if os.path.exists(folder): shutil.rmtree(folder)
    os.makedirs(folder)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z: z.extractall(folder)   # (it keeps every name inside)
    else:
        tool = next((c for c in (['7z', 'x', '-y', '-o' + folder, path], ['7zz', 'x', '-y', '-o' + folder, path], ['bsdtar', '-xf', path, '-C', folder],
                                 ['tar', '-xf', path, '-C', folder] if os.name == 'nt' else None) if c and shutil.which(c[0])), None)
        if not tool: raise ValueError(f'{os.path.basename(path)}: 7-Zip is needed to open it (or unpack it yourself and give the folder)')
        subprocess.run(tool, check=True, stdout=subprocess.DEVNULL)
    top = os.path.realpath(folder)
    for root, dirs, names in os.walk(folder):
        for n in dirs + names:
            p = os.path.join(root, n)
            if os.path.islink(p) or not os.path.realpath(p).startswith(top + os.sep): raise ValueError(f'{os.path.basename(path)}: a file of it points outside')
    return folder
