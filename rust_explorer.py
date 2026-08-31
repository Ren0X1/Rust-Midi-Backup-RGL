# -*- coding: utf-8 -*-
"""Explorador de la carpeta instruments de Rust.

  - navegar por carpetas y ficheros, volver atras
  - buscar por nombre en todo el arbol
  - copiar el comando instruments.playrecording al portapapeles
  - simplificar MIDIs con simplificar_midi.py
  - eliminar ficheros
  - backup completo de la carpeta al Escritorio
  - subir el estado actual al repositorio de GitHub
"""
import os, sys, subprocess, shutil, datetime, ctypes

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(ROOT, 'simplificar_midi.py')
OUTDIR = os.path.join(ROOT, 'Simplificados')
SYNC = os.path.join(ROOT, 'git_sync.py')
PAGE_SIZE = 18
PLAYABLE = ('.mid', '.midi', '.rec')

# --------------------------------------------------------------- utilidades
def cls():
    os.system('cls' if os.name == 'nt' else 'clear')

def line(ch='='):
    print(ch * 64)

def set_clipboard(text):
    """Portapapeles via API de Windows (soporta tildes y comillas)."""
    if os.name != 'nt':
        try:
            subprocess.run(['pbcopy'], input=text, text=True, check=True)
            return True
        except Exception:
            return False
    CF_UNICODETEXT = 13
    GMEM_MOVEABLE = 0x0002
    u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
    k32.GlobalAlloc.restype = ctypes.c_void_p
    k32.GlobalLock.restype = ctypes.c_void_p
    k32.GlobalLock.argtypes = [ctypes.c_void_p]
    k32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    u32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
    u32.SetClipboardData.restype = ctypes.c_void_p
    buf = ctypes.create_unicode_buffer(text)
    size = ctypes.sizeof(buf)
    if not u32.OpenClipboard(None):
        return False
    try:
        u32.EmptyClipboard()
        h = k32.GlobalAlloc(GMEM_MOVEABLE, size)
        if not h:
            return False
        p = k32.GlobalLock(h)
        ctypes.memmove(p, buf, size)
        k32.GlobalUnlock(h)
        u32.SetClipboardData(CF_UNICODETEXT, h)
    finally:
        u32.CloseClipboard()
    return True

def desktop_dir():
    if os.name == 'nt':
        try:
            import winreg
            k = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r'Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders')
            v, _ = winreg.QueryValueEx(k, 'Desktop')
            v = os.path.expandvars(v)
            if os.path.isdir(v):
                return v
        except Exception:
            pass
    d = os.path.join(os.path.expanduser('~'), 'Desktop')
    return d if os.path.isdir(d) else os.path.expanduser('~')

def ask(prompt):
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)

def pause():
    ask('\n  Pulsa Enter para continuar...')

def human(n):
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return '%.1f %s' % (n, u) if u != 'B' else '%d B' % n
        n /= 1024.0

def play_command(path):
    """instruments.playrecording <nombre>  (entre comillas si hace falta)."""
    base = os.path.splitext(os.path.basename(path))[0]
    rel = os.path.relpath(path, ROOT)
    reln = os.path.splitext(rel)[0]
    def q(s):
        return '"%s"' % s if (' ' in s or '\\' in s or '/' in s) else s
    return ('instruments.playrecording ' + q(base),
            'instruments.playrecording ' + q(reln),
            reln != base)

def listdir(path):
    try:
        entries = list(os.scandir(path))
    except OSError:
        return [], []
    dirs, files = [], []
    for e in entries:
        if e.name.startswith('.'):
            continue
        try:
            (dirs if e.is_dir() else files).append(e.name)
        except OSError:
            pass
    key = lambda s: s.lower()
    return sorted(dirs, key=key), sorted(files, key=key)

# ------------------------------------------------------------------ acciones
def do_simplify_one(path):
    if os.path.splitext(path)[1].lower() not in ('.mid', '.midi'):
        return 'Solo se pueden simplificar ficheros .mid'
    if not os.path.isfile(SCRIPT):
        return 'Falta simplificar_midi.py en la carpeta instruments.'
    base = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(OUTDIR, exist_ok=True)
    dest = os.path.join(OUTDIR, base + '.mid')
    if os.path.abspath(dest) == os.path.abspath(path):
        dest = os.path.join(OUTDIR, base + '_s.mid')
    cls(); line()
    print('  SIMPLIFICANDO')
    line()
    print('\n  Origen  : %s' % os.path.basename(path))
    print('  Destino : Simplificados\\%s\n' % os.path.basename(dest))
    subprocess.call([sys.executable, SCRIPT, '--one', path, dest])
    pause()
    return None

def do_simplify_all(folder):
    if not os.path.isfile(SCRIPT):
        return 'Falta simplificar_midi.py en la carpeta instruments.'
    mids = [f for f in os.listdir(folder) if f.lower().endswith('.mid')]
    if not mids:
        return 'No hay ficheros .mid en esta carpeta.'
    if ask('\n  Simplificar los %d .mid de esta carpeta? (S/N): ' % len(mids)).lower() != 's':
        return 'Cancelado.'
    os.makedirs(OUTDIR, exist_ok=True)
    cls(); line()
    print('  SIMPLIFICANDO CARPETA')
    line(); print()
    subprocess.call([sys.executable, SCRIPT, folder, OUTDIR])
    pause()
    return 'Listo. Resultados en la carpeta Simplificados.'

def do_delete(path):
    name = os.path.basename(path)
    if os.path.abspath(path) in (os.path.abspath(SCRIPT), os.path.abspath(__file__),
                                 os.path.abspath(SYNC)):
        return 'Ese fichero es parte de la herramienta; no se borra desde aqui.'
    if ask('\n  ELIMINAR "%s" de forma permanente? (S/N): ' % name).lower() != 's':
        return 'Cancelado.'
    try:
        os.remove(path)
    except OSError as ex:
        return 'No se ha podido eliminar: %s' % ex
    return 'Eliminado: %s' % name

def do_backup():
    dest_root = desktop_dir()
    stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    dest = os.path.join(dest_root, 'instruments_backup_' + stamp)
    cls(); line()
    print('  BACKUP DE LA CARPETA INSTRUMENTS')
    line()
    print('\n  Origen  : %s' % ROOT)
    print('  Destino : %s' % dest)
    print('\n  Son unos 2 GB y ~90.000 ficheros: puede tardar varios minutos.')
    if ask('\n  Continuar? (S/N): ').lower() != 's':
        return 'Backup cancelado.'
    print('\n  Copiando...')
    if os.name == 'nt':
        rc = subprocess.call(['robocopy', ROOT, dest, '/E', '/R:1', '/W:1',
                              '/NFL', '/NDL', '/NJH', '/NJS', '/XD', '.git'],
                             stdout=subprocess.DEVNULL)
        ok = rc < 8
    else:
        try:
            shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns('.git'))
            ok = True
        except Exception:
            ok = False
    pause()
    if not ok:
        return 'ERROR durante el backup.'
    return 'Backup creado en el Escritorio: ' + os.path.basename(dest)

def do_git_sync():
    if not os.path.isfile(SYNC):
        return 'Falta git_sync.py en la carpeta instruments.'
    cls()
    subprocess.call([sys.executable, SYNC])
    pause()
    return None

# ------------------------------------------------------------------ busqueda
def do_search():
    q = ask('\n  Buscar (parte del nombre): ').lower()
    if not q:
        return None, 'Busqueda cancelada.'
    print('  Buscando en %s ...' % ROOT)
    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d != '.git']
        for f in filenames:
            if q in f.lower() and os.path.splitext(f)[1].lower() in PLAYABLE:
                hits.append(os.path.join(dirpath, f))
                if len(hits) >= 500:
                    break
        if len(hits) >= 500:
            break
    if not hits:
        return None, 'Sin resultados para "%s".' % q
    page = 0
    while True:
        cls(); line()
        print('  RESULTADOS DE "%s"   (%d%s)' % (q, len(hits), '+' if len(hits) >= 500 else ''))
        line(); print()
        mx = (len(hits) - 1) // PAGE_SIZE
        page = max(0, min(page, mx))
        for i in range(page * PAGE_SIZE, min((page + 1) * PAGE_SIZE, len(hits))):
            rel = os.path.relpath(hits[i], ROOT)
            print('   [%d]  %s' % (i + 1, rel))
        print('\n  ---- pagina %d de %d ----' % (page + 1, mx + 1))
        print('\n  [numero] abrir   [S] siguiente   [A] anterior   [0] volver\n')
        c = ask('  Opcion: ')
        if c in ('0', ''):
            return None, None
        if c.lower() == 's':
            page += 1; continue
        if c.lower() == 'a':
            page -= 1; continue
        if c.isdigit() and 1 <= int(c) <= len(hits):
            return hits[int(c) - 1], None

# --------------------------------------------------------------- menu ficha
def file_menu(path):
    msg = None
    while True:
        if not os.path.isfile(path):
            return
        cmd1, cmd2, insub = play_command(path)
        ext = os.path.splitext(path)[1].lower()
        cls(); line()
        print('  FICHERO')
        line()
        print('\n   Nombre  : %s' % os.path.basename(path))
        print('   Carpeta : instruments\\%s' % os.path.relpath(os.path.dirname(path), ROOT).replace('.', ''))
        try:
            print('   Tamano  : %s' % human(os.path.getsize(path)))
        except OSError:
            pass
        print('\n   Comando Rust:\n      %s' % cmd1)
        if insub:
            print('\n   Esta en una subcarpeta. Si Rust no lo encuentra, prueba la')
            print('   opcion 2 o mueve el fichero a la raiz de instruments.')
        print()
        line('-')
        print('   [1] Copiar comando al portapapeles')
        if insub:
            print('   [2] Copiar comando con la ruta de la subcarpeta')
        if ext in ('.mid', '.midi'):
            print('   [3] Simplificar este MIDI')
        elif ext == '.rec':
            print('   [3] Simplificar  --  no disponible para .rec')
        else:
            print('   [3] Simplificar  --  solo ficheros .mid')
        print('   [4] Eliminar fichero')
        print('   [0] Volver')
        line('-')
        if msg:
            print('\n  >> %s' % msg)
            msg = None
        c = ask('\n  Opcion: ')
        if c == '0':
            return
        elif c == '1':
            msg = ('Copiado: ' + cmd1) if set_clipboard(cmd1) else 'No se pudo copiar.'
        elif c == '2' and insub:
            msg = ('Copiado: ' + cmd2) if set_clipboard(cmd2) else 'No se pudo copiar.'
        elif c == '3':
            msg = do_simplify_one(path)
        elif c == '4':
            msg = do_delete(path)
            if msg and msg.startswith('Eliminado'):
                print('\n  >> %s' % msg)
                pause()
                return
        else:
            msg = 'Opcion no valida.'

# -------------------------------------------------------------- menu carpeta
def main():
    cur = ROOT
    page = 0
    msg = None
    while True:
        dirs, files = listdir(cur)
        items = [(d, True) for d in dirs] + [(f, False) for f in files]
        cls(); line()
        rel = os.path.relpath(cur, ROOT)
        print('  RUST - INSTRUMENTOS      instruments%s'
              % ('' if rel == '.' else '\\' + rel))
        line()
        if not items:
            print('\n  (carpeta vacia)')
            mx = 0
        else:
            mx = (len(items) - 1) // PAGE_SIZE
            page = max(0, min(page, mx))
            print()
            for i in range(page * PAGE_SIZE, min((page + 1) * PAGE_SIZE, len(items))):
                nm, isdir = items[i]
                if isdir:
                    print('   [%d]  > %s' % (i + 1, nm))
                else:
                    e = os.path.splitext(nm)[1].lower()
                    tag = '[MIDI]' if e in ('.mid', '.midi') else ('[REC]' if e == '.rec' else '')
                    print('   [%d]    %-42s %s' % (i + 1, nm[:42], tag))
            print('\n  ---- pagina %d de %d   (%d elementos) ----'
                  % (page + 1, mx + 1, len(items)))
        print()
        print('  [numero] abrir     [V] volver atras    [S] pag. siguiente')
        print('  [A] pag. anterior  [F] buscar          [T] simplificar .mid de aqui')
        print('  [B] backup al Escritorio               [G] subir a GitHub')
        print('  [Q] salir')
        if msg:
            print('\n  >> %s' % msg)
            msg = None
        c = ask('\n  Opcion: ')

        if c.lower() == 'q':
            return
        elif c.lower() == 'v':
            if os.path.abspath(cur) == os.path.abspath(ROOT):
                msg = 'Ya estas en la carpeta instruments.'
            else:
                cur = os.path.dirname(cur); page = 0
        elif c.lower() == 's':
            page += 1
        elif c.lower() == 'a':
            page -= 1
        elif c.lower() == 'b':
            msg = do_backup()
        elif c.lower() == 'g':
            msg = do_git_sync()
        elif c.lower() == 't':
            msg = do_simplify_all(cur)
        elif c.lower() == 'f':
            hit, msg2 = do_search()
            msg = msg2
            if hit:
                file_menu(hit)
        elif c.isdigit() and 1 <= int(c) <= len(items):
            nm, isdir = items[int(c) - 1]
            if isdir:
                cur = os.path.join(cur, nm); page = 0
            else:
                file_menu(os.path.join(cur, nm))
        elif c:
            msg = 'Opcion no valida.'

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
