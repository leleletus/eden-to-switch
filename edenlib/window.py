"""The program's window (tkinter, which comes with Python). It fills in the same options as the command line and runs the same conversion."""
import os, queue, subprocess, sys, threading, tkinter as tk
from tkinter import filedialog, messagebox, ttk
from . import gamebanana, lang, packs
from .lang import L

class Out:
    """what the conversion prints, to the window"""
    def __init__(self, q): self.q = q
    def write(self, s): self.q.put(('text', s))
    def flush(self): pass

def show(path):
    if os.name == 'nt': os.startfile(path)
    else: subprocess.Popen(['open' if sys.platform == 'darwin' else 'xdg-open', path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

class Window:
    def __init__(self, a, run, places):
        self.a, self.run, self.places = a, run, places; self.q = queue.Queue(); self.busy = False; self.sizing = 0
        self.root = r = tk.Tk(); r.title('eden-to-switch'); r.minsize(820, 640); r.protocol('WM_DELETE_WINDOW', self.close)
        near = places(); V = tk.StringVar
        self.eden = V(value=near[0] if near else ''); self.out = V(value=os.path.join(os.path.expanduser('~'), 'eden_switch')); self.console = V(value='2'); self.dlc = V(value='all'); self.numbers = V()
        self.ft, self.sega, self.bot = tk.BooleanVar(value=True), tk.BooleanVar(value=True), tk.BooleanVar(value=False); self.lyrics = V(value='romaji')
        if r.tk.call('tk', 'windowingsystem') == 'x11': ttk.Style().theme_use('clam')
        self.words = V(); self.have = {}; self.ticks = {}; self.extra = []; self.found = []
        self.body = None; self.draw(); self.look_in(); r.after(80, self.poll)

    # --- the window ---
    def draw(self):
        if self.body: self.body.destroy()
        self.body = b = ttk.Frame(self.root, padding=10); b.pack(fill='both', expand=True); b.columnconfigure(0, weight=1); b.columnconfigure(1, weight=1); b.rowconfigure(1, weight=1); b.rowconfigure(4, weight=1)
        top = ttk.Frame(b); top.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 6)); top.columnconfigure(0, weight=1)
        ttk.Label(top, wraplength=640, justify='left', text=L('Eden Project and other PC packs, for your own Project DIVA Mega Mix (1.0.6) on the Switch. The PC files are only read. Almost all of this is other people’s work.',
              'Eden Project y otros packs de PC, para tu propio Project DIVA Mega Mix (1.0.6) de Switch. Los archivos de PC solo se leen. Casi todo esto es trabajo de otras personas.')).grid(row=0, column=0, sticky='w')
        ttk.Button(top, text=L('Credits', 'Créditos'), command=self.credits).grid(row=0, column=1, padx=4)
        ttk.Button(top, text=L('Español', 'English'), command=self.language).grid(row=0, column=2)
        # the packs
        f = ttk.LabelFrame(b, text=L('1. Packs', '1. Packs'), padding=6); f.grid(row=1, column=0, sticky='nsew', padx=(0, 5)); f.columnconfigure(0, weight=1); f.rowconfigure(1, weight=1)
        line = ttk.Frame(f); line.grid(row=0, column=0, columnspan=2, sticky='ew'); line.columnconfigure(0, weight=1)
        e = ttk.Entry(line, textvariable=self.eden); e.grid(row=0, column=0, sticky='ew'); e.bind('<Return>', lambda _: self.look_in())
        ttk.Button(line, text=L('Folder…', 'Carpeta…'), command=self.choose).grid(row=0, column=1, padx=(4, 0))
        self.list = ttk.Treeview(f, show='tree', selectmode='none', height=9); self.list.grid(row=1, column=0, sticky='nsew', pady=4); self.list.bind('<Button-1>', self.tick); self.list.bind('<space>', self.tick)
        s = ttk.Scrollbar(f, command=self.list.yview); s.grid(row=1, column=1, sticky='ns', pady=4); self.list.configure(yscrollcommand=s.set)
        line = ttk.Frame(f); line.grid(row=2, column=0, columnspan=2, sticky='ew'); line.columnconfigure(2, weight=1)
        ttk.Button(line, text=L('All', 'Todos'), command=lambda: self.all(True)).grid(row=0, column=0); ttk.Button(line, text=L('None', 'Ninguno'), command=lambda: self.all(False)).grid(row=0, column=1, padx=4)
        self.total = ttk.Label(line); self.total.grid(row=0, column=2, sticky='e')
        # what else
        f = ttk.LabelFrame(b, text=L('2. Your console', '2. Tu consola'), padding=6); f.grid(row=1, column=1, sticky='nsew', padx=(5, 0)); f.columnconfigure(0, weight=1)
        for t, v in ((L('Switch 2 (nx2-flow)', 'Switch 2 (nx2-flow)'), '2'), (L('Switch 1 (Atmosphère): not tested on a real one yet', 'Switch 1 (Atmosphère): sin probar aún en una de verdad'), '1'), (L('Both', 'Las dos'), 'both')): ttk.Radiobutton(f, text=t, value=v, variable=self.console).grid(sticky='w')
        ttk.Label(f, text=L('DLC that you have:', 'DLC que tienes:')).grid(sticky='w', pady=(6, 0)); line = ttk.Frame(f); line.grid(sticky='w')
        for t, v in ((L('all', 'todos'), 'all'), (L('none', 'ninguno'), 'none'), (L('these:', 'estos:'), 'some')): ttk.Radiobutton(line, text=t, value=v, variable=self.dlc).pack(side='left')
        e = ttk.Entry(line, textvariable=self.numbers, width=16); e.pack(side='left'); e.bind('<Key>', lambda _: self.dlc.set('some'))
        ttk.Label(f, foreground='#666', text=L('numbers 1 to 37: the end of the title id (…B001 is 1)', 'números del 1 al 37: el final del id (…B001 es el 1)')).grid(sticky='w')
        ttk.Separator(f).grid(sticky='ew', pady=6)
        for t, v in ((L('Future Tone look (L3): shaders by LegoSuperMarioSonicMoon', 'Aspecto Future Tone (L3): shaders de LegoSuperMarioSonicMoon'), self.ft), (L('SEGA logo with its voice: mod by SuperOkazaki', 'Logo de SEGA con su voz: mod de SuperOkazaki'), self.sega),
                     (L('Bot (ZR): the game plays by itself, without scores', 'Bot (ZR): el juego toca solo, sin puntuación'), self.bot)): ttk.Checkbutton(f, text=t, variable=v).grid(sticky='w')
        ttk.Label(f, text=L('Lyrics:', 'Letras:')).grid(sticky='w', pady=(6, 0)); line = ttk.Frame(f); line.grid(sticky='w')
        for t, v in ((L('as sung (romaji)', 'como se canta (romaji)'), 'romaji'), (L('English translation', 'traducida al inglés'), 'english'), (L('Japanese', 'japonés'), 'japanese')): ttk.Radiobutton(line, text=t, value=v, variable=self.lyrics).pack(side='left')
        # more mods
        f = ttk.LabelFrame(b, text=L('3. More mods, if you want (GameBanana, or a folder or .zip of yours)', '3. Más mods, si quieres (GameBanana, o una carpeta o .zip tuyo)'), padding=6); f.grid(row=2, column=0, columnspan=2, sticky='ew', pady=6); f.columnconfigure(0, weight=1); f.columnconfigure(1, weight=1)
        line = ttk.Frame(f); line.grid(row=0, column=0, columnspan=2, sticky='ew'); line.columnconfigure(0, weight=1)
        e = ttk.Entry(line, textvariable=self.words); e.grid(row=0, column=0, sticky='ew'); e.bind('<Return>', lambda _: self.search())
        for i, (t, c) in enumerate(((L('Search', 'Buscar'), self.search), (L('.zip…', '.zip…'), self.own_file), (L('Folder…', 'Carpeta…'), self.own_folder)), 1): ttk.Button(line, text=t, command=c).grid(row=0, column=i, padx=(4, 0))
        self.results = tk.Listbox(f, height=4, activestyle='none'); self.results.grid(row=1, column=0, sticky='ew', pady=(4, 0), padx=(0, 3)); self.results.bind('<Double-1>', self.add)
        self.added = tk.Listbox(f, height=4, activestyle='none'); self.added.grid(row=1, column=1, sticky='ew', pady=(4, 0), padx=(3, 0)); self.added.bind('<Double-1>', self.drop)
        ttk.Label(f, foreground='#666', text=L('found: double click to add', 'encontrados: doble clic para añadir')).grid(row=2, column=0, sticky='w'); ttk.Label(f, foreground='#666', text=L('added: double click to take out', 'añadidos: doble clic para quitar')).grid(row=2, column=1, sticky='w', padx=(3, 0))
        # go
        f = ttk.Frame(b); f.grid(row=3, column=0, columnspan=2, sticky='ew'); f.columnconfigure(1, weight=1)
        ttk.Label(f, text=L('4. New folder for the result:', '4. Carpeta nueva para el resultado:')).grid(row=0, column=0); ttk.Entry(f, textvariable=self.out).grid(row=0, column=1, sticky='ew', padx=4)
        ttk.Button(f, text=L('Folder…', 'Carpeta…'), command=self.choose_out).grid(row=0, column=2)
        self.go = ttk.Button(f, text=L('Convert', 'Convertir'), command=self.start); self.go.grid(row=0, column=3, padx=4); self.open = ttk.Button(f, text=L('Open the result', 'Abrir el resultado'), command=lambda: show(self.out.get()), state='disabled'); self.open.grid(row=0, column=4)
        f = ttk.Frame(b); f.grid(row=4, column=0, columnspan=2, sticky='nsew', pady=(6, 0)); f.columnconfigure(0, weight=1); f.rowconfigure(1, weight=1)
        self.bar = ttk.Progressbar(f, mode='indeterminate'); self.bar.grid(row=0, column=0, columnspan=2, sticky='ew')
        self.log = tk.Text(f, height=9, wrap='word', state='disabled'); self.log.grid(row=1, column=0, sticky='nsew'); s = ttk.Scrollbar(f, command=self.log.yview); s.grid(row=1, column=1, sticky='ns'); self.log.configure(yscrollcommand=s.set)
        self.fill(); self.names()

    def language(self):
        if self.busy: return
        lang.code = 'en' if lang.code == 'es' else 'es'; was = self.log.get('1.0', 'end-1c'), str(self.open['state']); self.draw(); self.write(was[0]); self.open.configure(state=was[1])
    def write(self, s): self.log.configure(state='normal'); self.log.insert('end', s); self.log.see('end'); self.log.configure(state='disabled')
    def credits(self):
        w = tk.Toplevel(self.root); w.title(L('Credits', 'Créditos')); t = tk.Text(w, wrap='word', width=100, height=36); t.pack(fill='both', expand=True)
        t.insert('1.0', open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'CREDITS.md'), encoding='utf-8').read()); t.configure(state='disabled')

    # --- packs ---
    def choose(self):
        if d := filedialog.askdirectory(initialdir=self.eden.get() or None): self.eden.set(os.path.normpath(d)); self.look_in()
    def choose_out(self):
        if d := filedialog.askdirectory(): self.out.set(os.path.join(os.path.normpath(d), 'eden_switch') if os.listdir(d) and not os.path.exists(os.path.join(d, '.eden-to-switch.json')) else os.path.normpath(d))
    def look_in(self):
        d = self.eden.get().strip().strip('"'); self.have = packs.found(d) if d and os.path.isdir(d) else {}; self.ticks = {n: True for n in self.have}; self.sizes = {}; self.sizing += 1; self.fill()
        def measure(turn=self.sizing, have=dict(self.have)):   # (tens of thousands of files: out of the window's way)
            for n, p in have.items(): self.q.put(('size', turn, n, packs.size(p)))
        threading.Thread(target=measure, daemon=True).start()
    def fill(self):
        self.list.delete(*self.list.get_children())
        for n in self.have: self.list.insert('', 'end', iid=n, text=self.name(n))
        self.sum()
    def name(self, n): return ('☑ ' if self.ticks[n] else '☐ ') + n + (f'   ({self.sizes[n] / 1e9:.2f} GB)' if n in self.sizes else '')
    def sum(self): self.total.configure(text=L('no packs in that folder', 'en esa carpeta no hay packs') if not self.have else f'{sum(self.ticks.values())} packs, {sum(self.sizes.get(n, 0) for n, t in self.ticks.items() if t) / 1e9:.1f} GB')
    def tick(self, e):
        n = self.list.identify_row(e.y) if e.type == tk.EventType.ButtonPress else self.list.focus()
        if n in self.ticks: self.ticks[n] = not self.ticks[n]; self.list.item(n, text=self.name(n)); self.sum()
    def all(self, on):
        self.ticks = {n: on for n in self.have}; self.fill()

    # --- more mods ---
    def names(self):
        self.added.delete(0, 'end'); self.results.delete(0, 'end')
        for _, n in self.extra: self.added.insert('end', n)
        for _, n in self.found: self.results.insert('end', n)
    def search(self):
        w = self.words.get().strip()
        if not w: return
        self.found = []; self.names(); self.results.insert('end', L('looking…', 'buscando…'))
        def go():
            try: r = [(f'gb:{i}', f'{n} — {who} [{game}]') for i, n, who, game in gamebanana.search(w)]; self.q.put(('found', r))
            except (OSError, ValueError, KeyError) as e: self.q.put(('found', [(None, f'{e}')]))
        threading.Thread(target=go, daemon=True).start()
    def add(self, _=None):
        for i in self.results.curselection():
            if i < len(self.found) and self.found[i][0] and self.found[i] not in self.extra: self.extra.append(self.found[i]); self.names()
    def drop(self, _=None):
        for i in self.added.curselection(): del self.extra[i]; self.names()
    def own(self, p):
        if p: self.extra.append((os.path.normpath(p), os.path.basename(os.path.normpath(p)))); self.names()
    def own_file(self): self.own(filedialog.askopenfilename(filetypes=[('Mods', '*.zip *.7z *.rar'), ('*', '*')]))
    def own_folder(self): self.own(filedialog.askdirectory())

    # --- the conversion ---
    def start(self):
        if self.busy: return
        a = self.a; chosen = [n for n, t in self.ticks.items() if t]
        if not chosen: return messagebox.showerror('eden-to-switch', L('Choose the folder with the packs, and at least one of them.', 'Elige la carpeta con los packs, y al menos uno de ellos.'))
        a.eden = self.eden.get().strip().strip('"'); a.packs = 'all' if len(chosen) == len(self.have) else ','.join(chosen); a.console = self.console.get(); a.dlc = self.numbers.get().strip() or 'none' if self.dlc.get() == 'some' else self.dlc.get()
        a.future_tone, a.sega_voice, a.bot = self.ft.get(), self.sega.get(), self.bot.get(); a.lyrics = self.lyrics.get(); a.extra = [x for x, _ in self.extra]; a.out = self.out.get().strip().strip('"')
        if not a.out: return messagebox.showerror('eden-to-switch', L('Choose a folder for the result.', 'Elige una carpeta para el resultado.'))
        self.busy = True; self.go.configure(state='disabled'); self.open.configure(state='disabled'); self.bar.start(12); self.log.configure(state='normal'); self.log.delete('1.0', 'end'); self.log.configure(state='disabled')
        def go():
            old = sys.stdout; sys.stdout = Out(self.q)
            try: end = self.run(a, self.which)
            except Exception as e: print(f'\nERROR: {e}'); end = 2
            finally: sys.stdout = old
            self.q.put(('end', end))
        threading.Thread(target=go, daemon=True).start()
    def which(self, p):
        """(asked from the conversion's thread) which of the files of a page"""
        done = threading.Event(); r = [0]; self.q.put(('ask', p, r, done)); done.wait(); return r[0]
    def ask(self, p, r, done):
        w = tk.Toplevel(self.root); w.title(p['name']); w.transient(self.root); ttk.Label(w, text=L('This page has several files. Which one?', 'Esa página tiene varios archivos. ¿Cuál?'), padding=8).pack()
        box = tk.Listbox(w, width=90, height=min(12, len(p['files']))); box.pack(padx=8); [box.insert('end', f'{f["name"]} ({f["size"] / 1e6:.0f} MB) {f["about"]}') for f in p['files']]; box.selection_set(0)
        def ok(*_): r[0] = (box.curselection() or (0,))[0]; w.destroy(); done.set()
        ttk.Button(w, text='OK', command=ok).pack(pady=8); box.bind('<Double-1>', ok); w.protocol('WM_DELETE_WINDOW', ok); w.lift()
    def poll(self):
        try:
            for _ in range(500):
                k, *x = self.q.get_nowait()
                if k == 'text': self.write(x[0])
                elif k == 'size' and x[0] == self.sizing: self.sizes[x[1]] = x[2]; self.list.item(x[1], text=self.name(x[1])); self.sum()
                elif k == 'found': self.found = x[0] or [(None, L('nothing found', 'nada'))]; self.names()
                elif k == 'ask': self.ask(*x)
                elif k == 'end':
                    self.busy = False; self.bar.stop(); self.go.configure(state='normal'); self.open.configure(state='normal' if x[0] != 2 else 'disabled')
                    if x[0] == 2: messagebox.showerror('eden-to-switch', L('It could not be finished: the reason is at the end of the text.', 'No se pudo terminar: el motivo está al final del texto.'))
                    else: messagebox.showinfo('eden-to-switch', L('Done. READ_ME.txt, in the result, says what to copy and where.', 'Hecho. El LEEME.txt del resultado dice qué copiar y dónde.') + ('' if x[0] == 0 else L('\n\nSome extra mod was left out: see the text.', '\n\nAlgún mod extra se quedó fuera: mira el texto.')))
        except queue.Empty: pass
        self.root.after(80, self.poll)
    def close(self):
        if not self.busy or messagebox.askyesno('eden-to-switch', L('It has not finished. Close it? (Next time it goes on with what is missing.)', 'No ha terminado. ¿Cerrar? (La próxima vez sigue con lo que falte.)')): self.root.destroy()

def main(a, run, places):
    Window(a, run, places).root.mainloop(); return 0
