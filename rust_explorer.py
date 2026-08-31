# -*- coding: utf-8 -*-
"""RNX Instruments Tool - explorador de la carpeta instruments de Rust.

Navegacion por flechas, interfaz neon, espanol / ingles.
  flechas    moverse
  ENTER      abrir
  IZQUIERDA  volver atras
  F T B G I  buscar / simplificar / backup / GitHub / idioma
  ESC o Q    salir
"""
import os, sys, subprocess, shutil, datetime, ctypes

from rust_lang import Lang, load_lang
import rust_ui as UI
from rust_ui import (C_CYAN, C_MAGENTA, C_YELLOW, C_GREEN, C_RED, C_GREY,
                     C_WHITE, C_RESET, C_ORANGE, C_DIM)

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(ROOT, 'simplificar_midi.py')
OUTDIR = os.path.join(ROOT, 'Simplificados')
SYNC = os.path.join(ROOT, 'git_sync.py')
PAGE_SIZE = 14
PLAYABLE = ('.mid', '.midi', '.rec')
PINNED = ('simplificados', 'legacy')

L = Lang()


# --------------------------------------------------------------- utilidades
def set_clipboard(text):
    """Portapapeles via API de Windows (soporta tildes y comillas)."""
    if os.name != 'nt':
        try:
            subprocess.run(['pbcopy'], input=text, text=True, check=True)
            return True
        except Exception:
            return False
    u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
    k32.GlobalAlloc.restype = ctypes.c_void_p
    k32.GlobalLock.restype = ctypes.c_void_p
    k32.GlobalLock.argtypes = [ctypes.c_void_p]
    k32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    u32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
    u32.SetClipboardData.restype = ctypes.c_void_p
    buf = ctypes.create_unicode_buffer(text)
    if not u32.OpenClipboard(None):
        return False
    try:
        u32.EmptyClipboard()
        h = k32.GlobalAlloc(0x0002, ctypes.sizeof(buf))
        if not h:
            return False
        p = k32.GlobalLock(h)
        ctypes.memmove(p, buf, ctypes.sizeof(buf))
        k32.GlobalUnlock(h)
        u32.SetClipboardData(13, h)          # CF_UNICODETEXT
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


def human(n):
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return '%d B' % n if u == 'B' else '%.1f %s' % (n, u)
        n /= 1024.0


def play_command(path):
    """instruments.playrecording <nombre>.

    Rust usa barras normales '/' para las subcarpetas, y comillas cuando
    el nombre lleva espacios.
    """
    base = os.path.splitext(os.path.basename(path))[0]
    reln = os.path.splitext(os.path.relpath(path, ROOT))[0].replace('\\', '/')

    def q(s):
        return '"%s"' % s if (' ' in s or '/' in s) else s

    return ('instruments.playrecording ' + q(base),
            'instruments.playrecording ' + q(reln),
            reln != base)


def listdir(path):
    """Carpetas + solo ficheros reproducibles. Simplificados y Legacy arriba."""
    try:
        entries = list(os.scandir(path))
    except OSError:
        return []
    dirs, files = [], []
    for e in entries:
        if e.name.startswith('.') or e.name == '__pycache__':
            continue
        try:
            if e.is_dir():
                dirs.append(e.name)
            elif os.path.splitext(e.name)[1].lower() in PLAYABLE:
                files.append(e.name)
        except OSError:
            pass

    def dkey(s):
        low = s.lower()
        return (PINNED.index(low) if low in PINNED else len(PINNED), low)

    return ([(d, True) for d in sorted(dirs, key=dkey)]
            + [(f, False) for f in sorted(files, key=lambda s: s.lower())])


def count_playable(path, cap=100000):
    n = 0
    try:
        for e in os.scandir(path):
            if e.is_file() and os.path.splitext(e.name)[1].lower() in PLAYABLE:
                n += 1
                if n >= cap:
                    break
    except OSError:
        pass
    return n


def rel_display(path):
    r = os.path.relpath(path, ROOT)
    return 'instruments' + ('' if r == '.' else '/' + r.replace('\\', '/'))


# ------------------------------------------------------------------ cabecera
def header(cur):
    UI.cls()
    items = listdir(cur)
    ndirs = sum(1 for _, d in items if d)
    status = '  '.join([
        UI.field('PATH', rel_display(cur), C_CYAN),
        UI.field('DIRS', ndirs, C_MAGENTA),
        UI.field('TRACKS', len(items) - ndirs, C_GREEN),
        UI.field('LANG', L.lang.upper(), C_YELLOW),
    ])
    UI.banner(L('app_title'), 'RNX SYSTEMS', status)


def sub_banner(text):
    UI.cls()
    UI.banner(L('app_title'), 'RNX SYSTEMS', C_MAGENTA + text + C_RESET)


# ------------------------------------------------------------------- idioma
def choose_language(first_run=False):
    sel = 0 if L.lang == 'es' else 1
    opts = [('Espanol', 'es', 'ES'), ('English', 'en', 'EN')]
    while True:
        sub_banner(L('lang_title'))
        print()
        UI.hint('  ' + L('lang_choose'))
        print()
        for i, (name, _, tag) in enumerate(opts):
            UI.item(name, i == sel, tag, C_CYAN, 30)
        print()
        UI.hint('  ' + L('nav_lang'))
        k = UI.read_key()
        if k == 'UP':
            sel = (sel - 1) % 2
        elif k == 'DOWN':
            sel = (sel + 1) % 2
        elif k in ('ENTER', 'RIGHT'):
            L.set(opts[sel][1])
            return L('lang_set')
        elif k in ('ESC', 'LEFT', 'BACK') and not first_run:
            return None
        elif k in ('1', '2'):
            L.set(opts[int(k) - 1][1])
            return L('lang_set')


# ------------------------------------------------------------------ acciones
def do_simplify_one(path):
    if os.path.splitext(path)[1].lower() not in ('.mid', '.midi'):
        return L('only_mid'), C_RED
    if not os.path.isfile(SCRIPT):
        return L('no_script'), C_RED
    base = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(OUTDIR, exist_ok=True)
    dest = os.path.join(OUTDIR, base + '.mid')
    if os.path.abspath(dest) == os.path.abspath(path):
        dest = os.path.join(OUTDIR, base + '_s.mid')
    sub_banner(L('simp_title'))
    print()
    print('  ' + UI.field(L('simp_src'), os.path.basename(path), C_CYAN))
    print('  ' + UI.field(L('simp_dst'),
                          'Simplificados/' + os.path.basename(dest), C_GREEN))
    print()
    UI.rule(C_GREY)
    sys.stdout.write(C_DIM); sys.stdout.flush()
    subprocess.call([sys.executable, SCRIPT, '--one', path, dest])
    sys.stdout.write(C_RESET)
    UI.rule(C_GREY)
    UI.pause(L('press_key'))
    return None, C_GREEN


def do_simplify_all(folder):
    if not os.path.isfile(SCRIPT):
        return L('no_script'), C_RED
    mids = [f for f in os.listdir(folder) if f.lower().endswith('.mid')]
    if not mids:
        return L('simp_all_none'), C_YELLOW
    sub_banner(L('simp_all_title'))
    print()
    if not L.yes(UI.prompt(L('simp_all_ask', len(mids)))):
        return L('cancelled'), C_YELLOW
    os.makedirs(OUTDIR, exist_ok=True)
    print()
    UI.rule(C_GREY)
    sys.stdout.write(C_DIM); sys.stdout.flush()
    subprocess.call([sys.executable, SCRIPT, folder, OUTDIR])
    sys.stdout.write(C_RESET)
    UI.rule(C_GREY)
    UI.pause(L('press_key'))
    return L('simp_all_done'), C_GREEN


def do_delete(path):
    name = os.path.basename(path)
    if not L.yes(UI.prompt(L('del_ask', name))):
        return L('cancelled'), C_YELLOW
    try:
        os.remove(path)
    except OSError as ex:
        return L('del_fail', ex), C_RED
    return L('del_ok', name), C_GREEN


def do_backup():
    stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    dest = os.path.join(desktop_dir(), 'instruments_backup_' + stamp)
    sub_banner(L('bk_title'))
    print()
    print('  ' + UI.field(L('bk_src'), ROOT, C_CYAN))
    print('  ' + UI.field(L('bk_dst'), dest, C_GREEN))
    print()
    UI.hint('  ' + L('bk_warn'))
    if not L.yes(UI.prompt(L('bk_ask'))):
        return L('bk_cancel'), C_YELLOW
    print('\n  ' + C_CYAN + L('bk_copying') + C_RESET)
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
    UI.pause(L('press_key'))
    return ((L('bk_ok', os.path.basename(dest)), C_GREEN) if ok
            else (L('bk_fail'), C_RED))


def do_git_sync():
    if not os.path.isfile(SYNC):
        return L('no_sync'), C_RED
    UI.cls()
    subprocess.call([sys.executable, SYNC])
    UI.pause(L('press_key'))
    return None, C_GREEN


# ------------------------------------------------------------------ busqueda
def do_search():
    sub_banner(L('se_head'))
    print()
    q = UI.prompt(L('se_ask')).lower()
    if not q:
        return None, (L('se_cancel'), C_YELLOW)
    print('\n  ' + C_CYAN + L('se_working') + C_RESET)
    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames
                       if not d.startswith('.') and d != '__pycache__']
        for f in filenames:
            if q in f.lower() and os.path.splitext(f)[1].lower() in PLAYABLE:
                hits.append(os.path.join(dirpath, f))
        if len(hits) >= 500:
            break
    if not hits:
        return None, (L('se_none', q), C_YELLOW)
    sel = 0
    while True:
        top = (sel // PAGE_SIZE) * PAGE_SIZE
        UI.cls()
        UI.banner(L('app_title'), 'RNX SYSTEMS',
                  UI.field(L('se_found'), '%d%s' % (len(hits), '+' if len(hits) >= 500 else ''), C_GREEN)
                  + '  ' + UI.field('QUERY', q, C_CYAN))
        print()
        for i in range(top, min(top + PAGE_SIZE, len(hits))):
            rel = os.path.relpath(hits[i], ROOT).replace('\\', '/')
            e = os.path.splitext(rel)[1].lower()
            UI.item(rel, i == sel, 'MIDI' if e != '.rec' else 'REC',
                    C_GREEN if e != '.rec' else C_ORANGE, 56)
        print()
        UI.hint('  %s %d/%d' % (L('pos'), sel + 1, len(hits)))
        UI.hint('  ' + L('nav_list'))
        k = UI.read_key()
        if k == 'UP':
            sel = (sel - 1) % len(hits)
        elif k == 'DOWN':
            sel = (sel + 1) % len(hits)
        elif k == 'PGUP':
            sel = max(0, sel - PAGE_SIZE)
        elif k == 'PGDN':
            sel = min(len(hits) - 1, sel + PAGE_SIZE)
        elif k in ('ENTER', 'RIGHT'):
            return hits[sel], None
        elif k in ('ESC', 'LEFT', 'BACK', 'q'):
            return None, None


# --------------------------------------------------------------- menu ficha
def file_menu(path):
    msg, mcol = None, C_YELLOW
    sel = 0
    while True:
        if not os.path.isfile(path):
            return
        cmd1, cmd2, insub = play_command(path)
        ext = os.path.splitext(path)[1].lower()
        ismid = ext in ('.mid', '.midi')

        actions = [('copy1', L('f_1'))]
        if insub:
            actions.append(('copy2', L('f_2')))
        actions.append(('simp', L('f_3_mid') if ismid else
                        (L('f_3_rec') if ext == '.rec' else L('f_3_other'))))
        actions.append(('del', L('f_4')))
        actions.append(('back', L('f_0')))
        sel = min(sel, len(actions) - 1)

        UI.cls()
        UI.banner(L('app_title'), 'RNX SYSTEMS',
                  UI.field('FILE', os.path.basename(path), C_CYAN))
        print()
        print('  ' + UI.field(L('f_folder'),
                              rel_display(os.path.dirname(path)), C_WHITE))
        try:
            print('  ' + UI.field(L('f_size'), human(os.path.getsize(path)), C_WHITE)
                  + '   ' + UI.field(L('f_type'),
                                     'MIDI' if ismid else ext[1:].upper(),
                                     C_GREEN if ismid else C_ORANGE))
        except OSError:
            pass
        print()
        print('  ' + C_GREY + L('f_cmd') + C_RESET)
        print('    ' + C_YELLOW + cmd1 + C_RESET)
        if insub:
            print()
            UI.hint('  ' + L('f_sub1'))
            UI.hint('  ' + L('f_sub2'))
        print()
        UI.rule(C_GREY)
        for i, (key, text) in enumerate(actions):
            disabled = (key == 'simp' and not ismid)
            UI.item(text, i == sel, 'N/A' if disabled else '',
                    C_RED if disabled else C_GREEN, 52)
        UI.rule(C_GREY)
        if msg:
            UI.msgline(msg, mcol)
            msg = None
        print()
        UI.hint('  ' + L('nav_file'))

        k = UI.read_key()
        if k == 'UP':
            sel = (sel - 1) % len(actions)
        elif k == 'DOWN':
            sel = (sel + 1) % len(actions)
        elif k in ('ESC', 'LEFT', 'BACK', 'q'):
            return
        elif k in ('ENTER', 'RIGHT'):
            act = actions[sel][0]
            if act == 'back':
                return
            elif act == 'copy1':
                msg, mcol = ((L('copied', cmd1), C_GREEN) if set_clipboard(cmd1)
                             else (L('copy_fail'), C_RED))
            elif act == 'copy2':
                msg, mcol = ((L('copied', cmd2), C_GREEN) if set_clipboard(cmd2)
                             else (L('copy_fail'), C_RED))
            elif act == 'simp':
                msg, mcol = do_simplify_one(path)
            elif act == 'del':
                msg, mcol = do_delete(path)
                if not os.path.isfile(path):
                    return


# -------------------------------------------------------------- menu carpeta
def main():
    UI.enable_ansi()
    if load_lang() is None:
        choose_language(first_run=True)
    cur, sel = ROOT, 0
    msg, mcol = None, C_YELLOW
    while True:
        items = listdir(cur)
        sel = max(0, min(sel, len(items) - 1)) if items else 0
        top = (sel // PAGE_SIZE) * PAGE_SIZE

        header(cur)
        print()
        if not items:
            UI.hint('  ' + L('empty'))
        else:
            for i in range(top, min(top + PAGE_SIZE, len(items))):
                nm, isdir = items[i]
                if isdir:
                    UI.item(nm + '/', i == sel, L('tag_dir'), C_MAGENTA)
                else:
                    e = os.path.splitext(nm)[1].lower()
                    UI.item(nm, i == sel, 'MIDI' if e != '.rec' else 'REC',
                            C_GREEN if e != '.rec' else C_ORANGE)
            if len(items) > PAGE_SIZE:
                print()
                UI.hint('  %s %d/%d' % (L('pos'), sel + 1, len(items)))
        print()
        UI.rule(C_GREY)
        print('  ' + '  '.join([
            C_CYAN + '[F] ' + C_GREY + L('k_search'),
            C_CYAN + '[T] ' + C_GREY + L('k_simp'),
            C_CYAN + '[B] ' + C_GREY + L('k_backup'),
            C_CYAN + '[G] ' + C_GREY + L('k_git'),
            C_CYAN + '[I] ' + C_GREY + L('k_lang'),
        ]) + C_RESET)
        UI.rule(C_GREY)
        if msg:
            UI.msgline(msg, mcol)
            msg = None
        print()
        UI.hint('  ' + L('nav_main'))

        k = UI.read_key()
        if k in ('q', 'ESC'):
            UI.cls()
            return
        elif k == 'UP' and items:
            sel = (sel - 1) % len(items)
        elif k == 'DOWN' and items:
            sel = (sel + 1) % len(items)
        elif k == 'PGUP':
            sel = max(0, sel - PAGE_SIZE)
        elif k == 'PGDN' and items:
            sel = min(len(items) - 1, sel + PAGE_SIZE)
        elif k == 'HOME':
            sel = 0
        elif k == 'END' and items:
            sel = len(items) - 1
        elif k in ('LEFT', 'BACK'):
            if os.path.abspath(cur) == os.path.abspath(ROOT):
                msg, mcol = L('at_root'), C_YELLOW
            else:
                parent, name = os.path.dirname(cur), os.path.basename(cur)
                pitems = listdir(parent)
                sel = next((i for i, (n, d) in enumerate(pitems) if n == name), 0)
                cur = parent
        elif k in ('ENTER', 'RIGHT') and items:
            nm, isdir = items[sel]
            if isdir:
                cur, sel = os.path.join(cur, nm), 0
            else:
                file_menu(os.path.join(cur, nm))
        elif k == 'i':
            m = choose_language()
            if m:
                msg, mcol = m, C_GREEN
        elif k == 'b':
            msg, mcol = do_backup()
        elif k == 'g':
            msg, mcol = do_git_sync()
        elif k == 't':
            msg, mcol = do_simplify_all(cur)
        elif k == 'f':
            hit, m = do_search()
            if m:
                msg, mcol = m
            if hit:
                file_menu(hit)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        UI.cls()
