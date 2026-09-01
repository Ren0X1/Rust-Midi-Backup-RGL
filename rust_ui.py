# -*- coding: utf-8 -*-
"""Interfaz cyberpunk / neon para las herramientas RNX.

Colores ANSI de 256 y navegacion por flechas, al estilo de
RNX Cache Cleaner.  Si la consola no es interactiva (entrada
redirigida) cae automaticamente a un modo por lineas.
"""
import os, sys

# ---------------------------------------------------------------- colores
ESC = '\x1b'
C_CYAN    = ESC + '[38;5;51m'
C_MAGENTA = ESC + '[38;5;201m'
C_YELLOW  = ESC + '[38;5;226m'
C_GREEN   = ESC + '[38;5;46m'
C_RED     = ESC + '[38;5;196m'
C_BLUE    = ESC + '[38;5;75m'
C_ORANGE  = ESC + '[38;5;208m'
C_GREY    = ESC + '[38;5;240m'
C_DIM     = ESC + '[38;5;245m'
C_WHITE   = ESC + '[38;5;255m'
C_RESET   = ESC + '[0m'
C_BOLD    = ESC + '[1m'
# --- resaltado de la fila seleccionada ---------------------------------
# Nada de '1;30': el atributo bold convierte el negro en gris claro en
# Windows Terminal y el texto de la fila seleccionada se vuelve ilegible
# sobre el fondo neon.  Aqui el color de texto va explicito en 256.
C_BLACK   = ESC + '[38;5;16m'
HL        = ESC + '[38;5;16;48;5;201m'   # negro sobre magenta
HL_CYAN   = ESC + '[38;5;16;48;5;51m'    # negro sobre cyan

WIDTH = 74
VERSION = '1.0'


def enable_ansi():
    """Activa las secuencias VT100 en la consola de Windows 10/11."""
    if os.name != 'nt':
        return
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        for handle in (-11, -12):                 # stdout, stderr
            h = k32.GetStdHandle(handle)
            mode = ctypes.c_uint32()
            if k32.GetConsoleMode(h, ctypes.byref(mode)):
                k32.SetConsoleMode(h, mode.value | 0x0004)
    except Exception:
        pass


def cls():
    sys.stdout.write(ESC + '[2J' + ESC + '[H')
    sys.stdout.flush()


def interactive():
    return sys.stdin is not None and sys.stdin.isatty()


# ---------------------------------------------------------------- teclado
_ARROWS = {
    b'H': 'UP',    b'P': 'DOWN',  b'K': 'LEFT',  b'M': 'RIGHT',
    b'I': 'PGUP',  b'Q': 'PGDN',  b'G': 'HOME',  b'O': 'END',
    b'S': 'DEL',
}

def read_key():
    """Devuelve UP/DOWN/LEFT/RIGHT/PGUP/PGDN/ENTER/ESC/BACK o la letra pulsada."""
    if not interactive():
        # modo por lineas, para pruebas y para consolas raras
        s = sys.stdin.readline()
        if not s:
            return 'ESC'
        s = s.strip()
        if s == '':
            return 'ENTER'
        up = s.upper()
        if up in ('UP', 'DOWN', 'LEFT', 'RIGHT', 'PGUP', 'PGDN', 'ENTER', 'ESC'):
            return up
        return s[0].lower()
    try:
        import msvcrt
    except ImportError:
        s = sys.stdin.readline().strip()
        return 'ENTER' if s == '' else (s[0].lower() if s else 'ESC')
    while True:
        ch = msvcrt.getch()
        if ch in (b'\x00', b'\xe0'):
            code = msvcrt.getch()
            key = _ARROWS.get(code)
            if key:
                return key
            continue
        if ch == b'\r':
            return 'ENTER'
        if ch == b'\x1b':
            return 'ESC'
        if ch == b'\x08':
            return 'BACK'
        if ch == b'\x03':
            raise KeyboardInterrupt
        try:
            return ch.decode('latin-1').lower()
        except Exception:
            continue


def prompt(text):
    """Pide una linea de texto mostrandola en cyan."""
    sys.stdout.write(C_CYAN + text + C_WHITE)
    sys.stdout.flush()
    try:
        v = input() if interactive() else sys.stdin.readline()
    except (EOFError, KeyboardInterrupt):
        v = ''
    sys.stdout.write(C_RESET)
    sys.stdout.flush()
    return (v or '').strip()


def pause(text):
    sys.stdout.write('\n  ' + C_GREY + text + C_RESET)
    sys.stdout.flush()
    if interactive():
        try:
            import msvcrt
            msvcrt.getch()
        except ImportError:
            sys.stdin.readline()
    else:
        sys.stdin.readline()
    print()


# ---------------------------------------------------------------- dibujo
def rule(color=C_MAGENTA):
    print('  ' + color + '=' * WIDTH + C_RESET)


BANNER_ART = [
    r'  ____  _   _ __  __ ',
    r' |  _ \| \ | |\ \/ / ',
    r' | |_) |  \| | \  /  ',
    r' |  _ <| |\  | /  \  ',
    r' |_| \_\_| \_|/_/\_\ ',
]


def banner(title, subtitle, status_line=None):
    rule()
    side = [
        '',
        C_YELLOW + C_BOLD + title + C_RESET,
        C_WHITE + 'v' + VERSION + C_GREY + '   ::   ' + C_WHITE + subtitle + C_RESET,
        '',
        '',
    ]
    for art, extra in zip(BANNER_ART, side):
        print('  ' + C_MAGENTA + '|' + C_CYAN + art + C_RESET + '  ' + extra)
    rule()
    if status_line:
        print('   ' + status_line)
        rule()


def field(label, value, vcolor=C_WHITE):
    return C_GREY + label + ' ' + vcolor + str(value) + C_RESET


def item(text, selected, tag='', tagcolor=C_GREEN, width=46, hl=HL):
    """Una fila de la lista; resaltada si selected.

    En la fila activa el texto va en negro sobre el fondo neon, para que
    se lea bien; la etiqueta queda fuera de la banda, en su color de
    siempre pero en negrita para que acompanie al resaltado.
    """
    text = text if len(text) <= width else text[:width - 1] + '~'
    if selected:
        print('   ' + hl + ' > ' + text.ljust(width) + ' ' + C_RESET
              + '  ' + C_BOLD + tagcolor + tag + C_RESET)
    else:
        print('   ' + C_GREY + '   ' + C_WHITE + text.ljust(width)
              + ' ' + C_RESET + '  ' + C_GREY + tag + C_RESET)


def hint(text):
    print('  ' + C_GREY + text + C_RESET)


def msgline(text, color=C_YELLOW):
    print('\n  ' + color + '>> ' + text + C_RESET)
