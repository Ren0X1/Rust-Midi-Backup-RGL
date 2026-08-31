# -*- coding: utf-8 -*-
"""Sube el estado actual de la carpeta instruments al repositorio de GitHub.

Hace todo el ciclo: init si hace falta, add, changelog, commit, tag y push.
El tag dispara el workflow que publica el ZIP como release.
"""
import os, sys, subprocess, datetime, re

ROOT = os.path.dirname(os.path.abspath(__file__))
REMOTE = 'https://github.com/Ren0X1/Rust-Midi-Backup-RGL.git'
CHANGELOG = os.path.join(ROOT, 'CHANGELOG.md')
BRANCH = 'main'


def run(args, capture=True, check=False):
    r = subprocess.run(args, cwd=ROOT,
                       stdout=subprocess.PIPE if capture else None,
                       stderr=subprocess.STDOUT if capture else None,
                       text=True, encoding='utf-8', errors='replace')
    if check and r.returncode != 0:
        print(r.stdout or '')
        raise SystemExit('  ERROR ejecutando: %s' % ' '.join(args))
    return r.returncode, (r.stdout or '').strip()


def line(ch='='):
    print(ch * 64)


def have_git():
    try:
        return run(['git', '--version'])[0] == 0
    except FileNotFoundError:
        return False


def ensure_repo():
    if not os.path.isdir(os.path.join(ROOT, '.git')):
        print('  Inicializando repositorio git...')
        run(['git', 'init'], check=True)
        run(['git', 'symbolic-ref', 'HEAD', 'refs/heads/' + BRANCH])
    # los MIDI son binarios: git no debe tocarlos nunca
    for k, v in (('core.autocrlf', 'false'),
                 ('core.safecrlf', 'false'),
                 ('core.longpaths', 'true'),
                 ('http.postBuffer', '524288000')):
        run(['git', 'config', k, v])


def ensure_remote():
    rc, out = run(['git', 'remote', 'get-url', 'origin'])
    if rc != 0:
        run(['git', 'remote', 'add', 'origin', REMOTE], check=True)
        return
    if out != REMOTE:
        print('  Actualizando la URL de origin...')
        run(['git', 'remote', 'set-url', 'origin', REMOTE])


def ensure_identity():
    for key, default in (('user.name', 'Rust MIDI Backup'),
                         ('user.email', 'rust-midi-backup@users.noreply.github.com')):
        rc, out = run(['git', 'config', key])
        if rc != 0 or not out:
            run(['git', 'config', key, default])


def next_version():
    """vAAAA.MM.DD, con sufijo .N si ya hay tags de hoy."""
    today = datetime.date.today().strftime('%Y.%m.%d')
    _, out = run(['git', 'tag', '--list', 'v%s*' % today])
    existing = [t for t in out.splitlines() if t.strip()]
    if not existing:
        return 'v' + today
    n = 1
    for t in existing:
        m = re.match(r'^v%s\.(\d+)$' % re.escape(today), t.strip())
        if m:
            n = max(n, int(m.group(1)) + 1)
    return 'v%s.%d' % (today, n)


def stats():
    _, out = run(['git', 'status', '--porcelain'])
    add = mod = dele = 0
    for l in out.splitlines():
        s = l[:2]
        if 'D' in s:
            dele += 1
        elif '?' in s or 'A' in s:
            add += 1
        else:
            mod += 1
    return add, mod, dele


def count_files():
    """Ficheros reproducibles que estan realmente en el repo."""
    _, out = run(['git', 'ls-files'])
    return sum(1 for f in out.splitlines()
               if f.lower().endswith(('.mid', '.midi', '.rec')))


def write_changelog(version, add, mod, dele, total):
    header = ('# 📜 Changelog\n\n'
              'All notable changes to this backup are listed here.\n'
              'Versions use the `vYYYY.MM.DD` scheme.\n\n')
    entry = ['## %s — %s\n' % (version, datetime.date.today().isoformat())]
    if add:
        entry.append('- ➕ %d file(s) added' % add)
    if mod:
        entry.append('- ✏️ %d file(s) modified' % mod)
    if dele:
        entry.append('- ❌ %d file(s) removed' % dele)
    if not (add or mod or dele):
        entry.append('- 🔄 Re-published with no content changes')
    entry.append('- 🎵 %d playable files in total' % total)
    entry.append('')
    body = '\n'.join(entry) + '\n'
    old = ''
    if os.path.isfile(CHANGELOG):
        with open(CHANGELOG, encoding='utf-8') as f:
            old = f.read()
        if old.startswith(header):
            old = old[len(header):]
        else:
            i = old.find('\n## ')
            old = old[i + 1:] if i >= 0 else ''
    with open(CHANGELOG, 'w', encoding='utf-8') as f:
        f.write(header + body + old)


def main():
    line()
    print('  SUBIR LA CARPETA INSTRUMENTS A GITHUB')
    line()
    print('\n  Repositorio: %s' % REMOTE)
    print('  Carpeta    : %s\n' % ROOT)

    if not have_git():
        print('  No se encuentra Git.')
        print('  Instalalo desde https://git-scm.com/download/win y vuelve a probar.')
        return 1

    ensure_repo()
    ensure_remote()
    ensure_identity()

    print('  Revisando cambios...')
    rc, _ = run(['git', 'add', '-A'])
    if rc != 0:
        print('  ERROR al preparar los ficheros.')
        return 1

    add, mod, dele = stats()
    rc, staged = run(['git', 'diff', '--cached', '--name-only'])
    nstaged = len([l for l in staged.splitlines() if l.strip()])
    rc_head, _ = run(['git', 'rev-parse', '--verify', 'HEAD'])
    first = rc_head != 0

    if nstaged == 0 and not first:
        print('\n  No hay cambios que subir. Todo esta ya sincronizado.')
        return 0

    total = count_files()
    version = next_version()

    print('\n  Version   : %s' % version)
    print('  Ficheros  : %d nuevos, %d modificados, %d borrados' % (add, mod, dele))
    print('  Total     : %d ficheros reproducibles' % total)
    if first:
        print('\n  Es la PRIMERA subida a este repositorio.')
    try:
        ok = input('\n  Subir ahora? (S/N): ').strip().lower()
    except (EOFError, KeyboardInterrupt):
        return 1
    if ok != 's':
        print('\n  Cancelado. No se ha subido nada.')
        return 0

    write_changelog(version, add, mod, dele, total)
    run(['git', 'add', '-A', 'CHANGELOG.md'])

    msg = '%s: +%d ~%d -%d (%d files)' % (version, add, mod, dele, total)
    print('\n  Creando commit...')
    rc, out = run(['git', 'commit', '-m', msg])
    if rc != 0 and 'nothing to commit' not in out:
        print(out)
        return 1

    run(['git', 'branch', '-M', BRANCH])
    run(['git', 'tag', '-a', version, '-m', msg])

    print('  Subiendo a GitHub (no cierres la ventana)...')
    rc, out = run(['git', 'push', '-u', 'origin', BRANCH], capture=True)
    print(out)
    if rc != 0:
        print('\n  ERROR al subir.')
        print('  Si pide usuario/contrasena usa un Personal Access Token,')
        print('  o instala GitHub CLI y ejecuta:  gh auth login')
        return 1

    rc, out = run(['git', 'push', 'origin', version])
    print(out)
    print('\n  Listo. Version %s publicada.' % version)
    print('  El workflow de GitHub creara el ZIP de la release automaticamente.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(1)
