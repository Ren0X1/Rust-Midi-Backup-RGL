# -*- coding: utf-8 -*-
"""Sube el estado actual de la carpeta instruments al repositorio de GitHub.

Hace todo el ciclo: init si hace falta, add, changelog, commit, tag y push.
El tag dispara el workflow que publica el ZIP como release.
"""
import os, sys, subprocess, datetime, re
from rust_lang import Lang
import rust_ui as UI
from rust_ui import C_CYAN, C_GREEN, C_YELLOW, C_RED, C_GREY, C_RESET, C_MAGENTA

L = Lang()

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
    UI.rule(C_MAGENTA if ch == '=' else C_GREY)


def have_git():
    try:
        return run(['git', '--version'])[0] == 0
    except FileNotFoundError:
        return False


def ensure_repo():
    if not os.path.isdir(os.path.join(ROOT, '.git')):
        print(L('g_init'))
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
        print(L('g_remote'))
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
    UI.enable_ansi()
    UI.cls()
    UI.banner(L('app_title'), 'RNX SYSTEMS', C_MAGENTA + L('g_title') + C_RESET)
    print(L('g_repo', REMOTE))
    print(L('g_folder', ROOT))

    if not have_git():
        print(L('g_nogit'))
        return 1

    ensure_repo()
    ensure_remote()
    ensure_identity()

    print(L('g_checking'))
    rc, _ = run(['git', 'add', '-A'])
    if rc != 0:
        print(L('g_adderr'))
        return 1

    add, mod, dele = stats()
    rc, staged = run(['git', 'diff', '--cached', '--name-only'])
    nstaged = len([l for l in staged.splitlines() if l.strip()])
    rc_head, _ = run(['git', 'rev-parse', '--verify', 'HEAD'])
    first = rc_head != 0

    if nstaged == 0 and not first:
        print(L('g_nochanges'))
        return 0

    total = count_files()
    version = next_version()

    print(L('g_version', version))
    print(L('g_files', add, mod, dele))
    print(L('g_total', total))
    if first:
        print(L('g_first'))
    try:
        ok = input(L('g_ask'))
    except (EOFError, KeyboardInterrupt):
        return 1
    if not L.yes(ok):
        print(L('g_cancel'))
        return 0

    write_changelog(version, add, mod, dele, total)
    run(['git', 'add', '-A', 'CHANGELOG.md'])

    msg = '%s: +%d ~%d -%d (%d files)' % (version, add, mod, dele, total)
    print(L('g_commit'))
    rc, out = run(['git', 'commit', '-m', msg])
    if rc != 0 and 'nothing to commit' not in out:
        print(out)
        return 1

    run(['git', 'branch', '-M', BRANCH])
    run(['git', 'tag', '-a', version, '-m', msg])

    print(L('g_pushing'))
    rc, out = run(['git', 'push', '-u', 'origin', BRANCH], capture=True)
    print(out)
    if rc != 0:
        print(L('g_pusherr'))
        return 1

    rc, out = run(['git', 'push', 'origin', version])
    print(out)
    print(L('g_done', version))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(1)
