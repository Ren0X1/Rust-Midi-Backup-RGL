# -*- coding: utf-8 -*-
"""Explorador de la carpeta instruments de Rust / Rust instruments browser.

  - navegar por carpetas y ficheros, volver atras
  - buscar por nombre en todo el arbol
  - copiar el comando instruments.playrecording al portapapeles
  - simplificar MIDIs con simplificar_midi.py
  - eliminar ficheros
  - backup completo de la carpeta al Escritorio
  - subir el estado actual al repositorio de GitHub
  - idioma espanol / ingles
"""
import os, sys, subprocess, shutil, datetime, ctypes
from rust_lang import Lang, load_lang

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(ROOT, 'simplificar_midi.py')
OUTDIR = os.path.join(ROOT, 'Simplificados')
SYNC = os.path.join(ROOT, 'git_sync.py')
PAGE_SIZE = 18
PLAYABLE = ('.mid', '.midi', '.rec')

L = Lang()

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
    ask(L('press_enter'))

def human(n):
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return '%d B' % n if u == 'B' else '%.1f %s' % (n, u)
        n /= 1024.0

def play_command(path):
    """instruments.playrecording <nombre>  (entre comillas si hace falta)."""
    base = os.path.splitext(os.path.basename(path))[0]
    reln = os.path.splitext(os.path.relpath(path, ROOT))[0]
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
        if e.name.startswith('.') or e.name == '__pycache__':
            continue
        try:
            (dirs if e.is_dir() else files).append(e.name)
        except OSError:
            pass
    # las carpetas propias van siempre las primeras
    PINNED = ('simplificados', 'legacy')
    def dkey(s):
        low = s.lower()
        return (PINNED.index(low) if low in PINNED else len(PINNED), low)
    return sorted(dirs, key=dkey), sorted(files, key=lambda s: s.lower())

# ------------------------------------------------------------------- idioma
def choose_language(first_run=False):
    while True:
        cls(); line()
        print('  ' + L('lang_title'))
        line(); print()
        print(L('lang_choose')); print()
        print(L('lang_opt_es'))
        print(L('lang_opt_en'))
        if not first_run:
            print(L('f_0'))
        print()
        c = ask(L('option'))
        if c == '1':
            L.set('es'); return L('lang_set')
        if c == '2':
            L.set('en'); return L('lang_set')
        if c == '0' and not first_run:
            return None

# ------------------------------------------------------------------ acciones
def do_simplify_one(path):
    if os.path.splitext(path)[1].lower() not in ('.mid', '.midi'):
        return L('only_mid')
    if not os.path.isfile(SCRIPT):
        return L('no_script')
    base = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(OUTDIR, exist_ok=True)
    dest = os.path.join(OUTDIR, base + '.mid')
    if os.path.abspath(dest) == os.path.abspath(path):
        dest = os.path.join(OUTDIR, base + '_s.mid')
    cls(); line()
    print('  ' + L('simp_title'))
    line(); print()
    print(L('simp_src', os.path.basename(path)))
    print(L('simp_dst', 'Simplificados\\' + os.path.basename(dest)))
    print()
    subprocess.call([sys.executable, SCRIPT, '--one', path, dest])
    pause()
    return None

def do_simplify_all(folder):
    if not os.path.isfile(SCRIPT):
        return L('no_script')
    mids = [f for f in os.listdir(folder) if f.lower().endswith('.mid')]
    if not mids:
        return L('simp_all_none')
    if not L.yes(ask(L('simp_all_ask', len(mids)))):
        return L('cancelled')
    os.makedirs(OUTDIR, exist_ok=True)
    cls(); line()
    print('  ' + L('simp_all_title'))
    line(); print()
    subprocess.call([sys.executable, SCRIPT, folder, OUTDIR])
    pause()
    return L('simp_all_done')

def do_delete(path):
    name = os.path.basename(path)
    protected = {os.path.abspath(p) for p in
                 (SCRIPT, __file__, SYNC, os.path.join(ROOT, 'rust_lang.py'))}
    if os.path.abspath(path) in protected:
        return L('del_protected')
    if not L.yes(ask(L('del_ask', name))):
        return L('cancelled')
    try:
        os.remove(path)
    except OSError as ex:
        return L('del_fail', ex)
    return L('del_ok', name)

def do_backup():
    stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    dest = os.path.join(desktop_dir(), 'instruments_backup_' + stamp)
    cls(); line()
    print('  ' + L('bk_title'))
    line()
    print(L('bk_src', ROOT))
    print(L('bk_dst', dest))
    print(L('bk_warn'))
    if not L.yes(ask(L('bk_ask'))):
        return L('bk_cancel')
    print(L('bk_copying'))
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
    return L('bk_ok', os.path.basename(dest)) if ok else L('bk_fail')

def do_git_sync():
    if not os.path.isfile(SYNC):
        return L('no_sync')
    cls()
    subprocess.call([sys.executable, SYNC])
    pause()
    return None

# ------------------------------------------------------------------ busqueda
def do_search():
    q = ask(L('se_ask')).lower()
    if not q:
        return None, L('se_cancel')
    print(L('se_working', ROOT))
    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not d.startswith('.')]
        for f in filenames:
            if q in f.lower() and os.path.splitext(f)[1].lower() in PLAYABLE:
                hits.append(os.path.join(dirpath, f))
        if len(hits) >= 500:
            break
    if not hits:
        return None, L('se_none', q)
    page = 0
    while True:
        cls(); line()
        print('  ' + L('se_title', q, len(hits), '+' if len(hits) >= 500 else ''))
        line(); print()
        mx = (len(hits) - 1) // PAGE_SIZE
        page = max(0, min(page, mx))
        for i in range(page * PAGE_SIZE, min((page + 1) * PAGE_SIZE, len(hits))):
            print('   [%d]  %s' % (i + 1, os.path.relpath(hits[i], ROOT)))
        print('\n' + L('se_page', page + 1, mx + 1))
        print('\n' + L('se_menu') + '\n')
        c = ask(L('option'))
        if c == '0' or c == '':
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
        rel = os.path.relpath(os.path.dirname(path), ROOT)
        cls(); line()
        print('  ' + L('f_title'))
        line(); print()
        print(L('f_name', os.path.basename(path)))
        print(L('f_folder', 'instruments' + ('' if rel == '.' else '\\' + rel)))
        try:
            print(L('f_size', human(os.path.getsize(path))))
        except OSError:
            pass
        print()
        print(L('f_cmd'))
        print('      ' + cmd1)
        if insub:
            print()
            print(L('f_sub1'))
            print(L('f_sub2'))
        print()
        line('-')
        print(L('f_1'))
        if insub:
            print(L('f_2'))
        if ext in ('.mid', '.midi'):
            print(L('f_3_mid'))
        elif ext == '.rec':
            print(L('f_3_rec'))
        else:
            print(L('f_3_other'))
        print(L('f_4'))
        print(L('f_0'))
        line('-')
        if msg:
            print('\n  >> %s' % msg)
            msg = None
        print()
        c = ask(L('option'))
        if c == '0':
            return
        elif c == '1':
            msg = L('copied', cmd1) if set_clipboard(cmd1) else L('copy_fail')
        elif c == '2' and insub:
            msg = L('copied', cmd2) if set_clipboard(cmd2) else L('copy_fail')
        elif c == '3':
            msg = do_simplify_one(path)
        elif c == '4':
            msg = do_delete(path)
            if msg and not os.path.isfile(path):
                print('\n  >> %s' % msg)
                pause()
                return
        else:
            msg = L('bad_option')

# -------------------------------------------------------------- menu carpeta
def main():
    if load_lang() is None:
        choose_language(first_run=True)
    cur, page, msg = ROOT, 0, None
    while True:
        dirs, files = listdir(cur)
        items = [(d, True) for d in dirs] + [(f, False) for f in files]
        cls(); line()
        rel = os.path.relpath(cur, ROOT)
        print('  %s      instruments%s'
              % (L('title'), '' if rel == '.' else '\\' + rel))
        line()
        if not items:
            print('\n  ' + L('empty'))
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
            print('\n  ' + L('page_of', page + 1, mx + 1, len(items)))
        print()
        print('  %-24s%-25s%s' % (L('m_open'), L('m_back'), L('m_next')))
        print('  %-24s%-25s%s' % (L('m_prev'), L('m_search'), L('m_simpall')))
        print('  %-24s%-25s%s' % (L('m_backup'), L('m_github'), L('m_lang')))
        print('  ' + L('m_quit'))
        if msg:
            print('\n  >> %s' % msg)
            msg = None
        print()
        c = ask(L('option'))
        low = c.lower()

        if low == 'q':
            return
        elif low == 'v':
            if os.path.abspath(cur) == os.path.abspath(ROOT):
                msg = L('at_root')
            else:
                cur, page = os.path.dirname(cur), 0
        elif low == 's':
            page += 1
        elif low == 'a':
            page -= 1
        elif low == 'i':
            msg = choose_language()
        elif low == 'b':
            msg = do_backup()
        elif low == 'g':
            msg = do_git_sync()
        elif low == 't':
            msg = do_simplify_all(cur)
        elif low == 'f':
            hit, msg = do_search()
            if hit:
                file_menu(hit)
        elif c.isdigit() and 1 <= int(c) <= len(items):
            nm, isdir = items[int(c) - 1]
            if isdir:
                cur, page = os.path.join(cur, nm), 0
            else:
                file_menu(os.path.join(cur, nm))
        elif c:
            msg = L('bad_option')

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
