# -*- coding: utf-8 -*-
"""Simplifica MIDIs a una sola linea melodica monofonica, tocable con un
unico instrumento. Prioriza los agudos (voz superior).

Estrategia:
  1. Agrupa las notas por (pista, canal) y descarta percusion (canal 10).
  2. Puntua cada grupo (cobertura, agudo, monofonia, densidad, nombre) y
     elige la pista melodica principal.
  3. Skyline correcto (nota mas aguda sonando en cada instante) dentro de
     esa pista -> linea monofonica.
  4. Rellena los silencios largos con el skyline del resto de pistas utiles.
  5. Limpia: duracion minima, adornos demasiado rapidos, notas repetidas.
  6. Pliega todo al rango de un instrumento (C3-C6) por octavas.
  7. Escribe un MIDI formato 0, una pista, un canal, con el tempo original.
"""
import struct, os, sys, glob, heapq

# ---------------- lectura ----------------
def read_vlq(d, i):
    v = 0
    while True:
        b = d[i]; i += 1
        v = (v << 7) | (b & 0x7F)
        if not (b & 0x80):
            return v, i

def write_vlq(v):
    out = bytearray([v & 0x7F]); v >>= 7
    while v:
        out.insert(0, (v & 0x7F) | 0x80); v >>= 7
    return bytes(out)

def parse_track(ch):
    ev = []; i = 0; t = 0; running = None
    n = len(ch)
    while i < n:
        dt, i = read_vlq(ch, i)
        t += dt
        if i >= n: break
        b = ch[i]
        if b == 0xFF:
            i += 1
            mtype = ch[i]; i += 1
            ln, i = read_vlq(ch, i)
            payload = ch[i:i+ln]; i += ln
            ev.append((t, 'meta', mtype, payload))
            running = None
            if mtype == 0x2F: break
        elif b in (0xF0, 0xF7):
            i += 1
            ln, i = read_vlq(ch, i)
            i += ln
            running = None
        else:
            if b & 0x80:
                status = b; i += 1; running = status
            else:
                status = running
                if status is None:
                    i += 1; continue
            hi = status & 0xF0; chan = status & 0x0F
            if hi in (0xC0, 0xD0):
                p1 = ch[i]; i += 1
                ev.append((t, 'ch', hi, chan, p1, 0))
            else:
                p1 = ch[i]; p2 = ch[i+1]; i += 2
                ev.append((t, 'ch', hi, chan, p1, p2))
    return ev

def parse_midi(path):
    d = open(path, 'rb').read()
    if d[:4] != b'MThd':
        raise ValueError('cabecera MThd ausente')
    hlen = struct.unpack('>I', d[4:8])[0]
    fmt, ntrks, div = struct.unpack('>HHH', d[8:14])
    i = 8 + hlen
    tracks = []
    while i + 8 <= len(d):
        cid = d[i:i+4]
        clen = struct.unpack('>I', d[i+4:i+8])[0]
        body = d[i+8:i+8+clen]
        i += 8 + clen
        if cid == b'MTrk':
            try:
                tracks.append(parse_track(body))
            except IndexError:
                pass
    return fmt, div, tracks

# ---------------- tempo ----------------
def build_tempo_map(tracks, div):
    raw = sorted({(e[0], struct.unpack('>I', b'\x00' + bytes(e[3][:3]))[0])
                  for tr in tracks for e in tr
                  if e[1] == 'meta' and e[2] == 0x51 and len(e[3]) >= 3})
    if not raw or raw[0][0] != 0:
        raw = [(0, 500000)] + [t for t in raw if t[0] != 0]
    out = []
    for tk, us in raw:
        if out and out[-1][0] == tk:
            out[-1] = (tk, us)
        else:
            out.append((tk, us))
    return out

def make_tick2sec(tempos, div):
    if div & 0x8000:
        fps = 256 - ((div >> 8) & 0xFF)
        tps = float(fps * (div & 0xFF)) or 1.0
        return lambda t: t / tps
    pts = []
    for idx, (tk, us) in enumerate(tempos):
        if idx == 0:
            pts.append((tk, 0.0, us))
        else:
            ptk, psec, pus = pts[-1]
            pts.append((tk, psec + (tk - ptk) * pus / 1e6 / div, us))
    def t2s(t):
        lo = pts[0]
        for p in pts:
            if p[0] <= t: lo = p
            else: break
        return lo[1] + (t - lo[0]) * lo[2] / 1e6 / div
    return t2s

# ---------------- notas por grupo ----------------
def collect_groups(tracks):
    """-> {(ti, chan): {'name': str, 'notes': [[st, en, pitch, vel], ...]}}"""
    groups = {}
    for ti, tr in enumerate(tracks):
        name = ''
        for e in tr:
            if e[1] == 'meta' and e[2] in (0x03, 0x04) and not name:
                try: name = bytes(e[3]).decode('latin-1').strip()
                except Exception: pass
        on = {}
        for e in tr:
            if e[1] != 'ch': continue
            t, _, hi, chan, p1, p2 = e
            if hi == 0x90 and p2 > 0:
                on.setdefault((chan, p1), []).append((t, p2))
            elif hi == 0x80 or (hi == 0x90 and p2 == 0):
                k = (chan, p1)
                if on.get(k):
                    st, vel = on[k].pop(0)
                    if t > st:
                        g = groups.setdefault((ti, chan), {'name': name, 'notes': []})
                        g['notes'].append([st, t, p1, vel])
        for (chan, p1), lst in on.items():   # notas sin note-off
            for st, vel in lst:
                g = groups.setdefault((ti, chan), {'name': name, 'notes': []})
                g['notes'].append([st, st + 1, p1, vel])
    for g in groups.values():
        g['notes'].sort(key=lambda n: (n[0], -n[2]))
    return groups

MEL_WORDS  = ('melod', 'lead', 'vocal', 'voz', 'voice', 'solo', 'cant', 'sing', 'main', 'tema')
INST_WORDS = ('guitar', 'guitarra', 'piano', 'sax', 'trumpet', 'trompeta', 'violin',
              'flute', 'flauta', 'clarinet', 'oboe', 'accordion', 'organ', 'synth')
BAD_BASS   = ('bass', 'bajo', 'contrabaj', 'tuba', 'sousa')
BAD_DRUM   = ('drum', 'perc', 'bater', 'kick', 'snare', 'hat', 'cymb')
BAD_PAD    = ('pad', 'string ensemble', 'strings', 'choir', 'ooh', 'aah', 'voices',
              'atmosphere', 'warm', 'halo', 'sweep', 'chord', 'acomp', 'accomp', 'harmony')

def clamp(x, a, b):
    return a if x < a else (b if x > b else x)

def group_stats(g, t2s, song_dur):
    ns = g['notes']
    if not ns:
        return None
    first, last = min(n[0] for n in ns), max(n[1] for n in ns)
    span = max(0.05, t2s(last) - t2s(first))
    sound = sum(t2s(n[1]) - t2s(n[0]) for n in ns)
    return {
        'n': len(ns), 'span': span, 'dens': len(ns) / span,
        'poly': sound / span, 'avgdur': sound / len(ns),
        'meanP': sum(n[2] for n in ns) / len(ns),
        'cov': span / max(song_dur, 0.05),
    }

def score_group(key, g, st):
    ti, chan = key
    nm = g['name'].lower()
    s = 0.0
    s += 2.6 * clamp(st['cov'], 0, 1)
    s += 1.6 * clamp((st['meanP'] - 46) / 28.0, 0, 1)          # agudos
    s += 1.3 / (1.0 + max(0.0, st['poly'] - 1.15))             # monofonia
    d = st['dens']
    s += 0.9 * (1.0 if 0.7 <= d <= 6.0 else clamp(d / 0.7, 0, 1) if d < 0.7
                else clamp(12.0 / d - 1.0, 0, 1))
    if st['avgdur'] > 1.5: s -= 1.6
    if st['avgdur'] < 0.045: s -= 1.2
    if st['meanP'] < 48: s -= 1.8
    if st['n'] < 10: s -= 1.5
    if any(w in nm for w in MEL_WORDS):  s += 2.0
    if any(w in nm for w in INST_WORDS): s += 0.4
    if any(w in nm for w in BAD_PAD):    s -= 1.5
    if any(w in nm for w in BAD_BASS):   s -= 3.0
    if any(w in nm for w in BAD_DRUM):   s -= 5.0
    return s

# ---------------- skyline ----------------
def skyline(notes):
    """Nota mas aguda sonando en cada instante -> lista monofonica."""
    if not notes:
        return []
    ordered = sorted(range(len(notes)), key=lambda i: notes[i][0])
    bounds = sorted({n[0] for n in notes} | {n[1] for n in notes})
    segs = []   # (tick_ini, indice_nota)
    heap = []; k = 0; cur = None
    for t in bounds:
        while k < len(ordered) and notes[ordered[k]][0] <= t:
            i = ordered[k]; k += 1
            heapq.heappush(heap, (-notes[i][2], notes[i][1], i))
        while heap and heap[0][1] <= t:
            heapq.heappop(heap)
        top = heap[0][2] if heap else None
        if top != cur:
            segs.append((t, top))
            cur = top
    out = []
    for si, (t, idx) in enumerate(segs):
        if idx is None:
            continue
        end = segs[si + 1][0] if si + 1 < len(segs) else notes[idx][1]
        end = min(end, notes[idx][1])
        if end <= t:
            continue
        st_, en_, p_, v_ = notes[idx]
        if out and out[-1][4] == idx and out[-1][1] >= t:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([t, end, p_, v_, idx])
    return [n[:4] for n in out]


# ---------------- melodia en material ultra-denso ----------------
def gate_artifacts(notes, t2s, velq=0.60, min_dur=0.07):
    """En transcripciones de audio la melodia son las notas con cuerpo:
    fuera las flojas (armonicos) y las ultracortas (ruido)."""
    if not notes:
        return notes
    vs = sorted(n[3] for n in notes)
    vt = vs[int(len(vs) * velq)]
    keep = [n for n in notes if n[3] >= vt and t2s(n[1]) - t2s(n[0]) >= min_dur]
    if len(keep) < max(30, 0.02 * len(notes)):
        return notes
    return keep

def dense_melody(notes, t2s, target_rate=6.0, leap=0.10):
    """Para pistas con decenas de ataques por segundo (transcripciones de
    audio, trackers): agrupa ataques, descarta armonicos flojos y elige la
    linea con programacion dinamica premiando agudo, energia y continuidad
    (evita los saltos que hacen irreconocible la melodia)."""
    if not notes:
        return []
    ns = sorted(notes, key=lambda n: n[0])
    win = clamp(1.0 / target_rate, 0.07, 0.16)

    clusters = []
    cur = [ns[0]]; t0 = t2s(ns[0][0])
    for n in ns[1:]:
        if t2s(n[0]) - t0 <= win:
            cur.append(n)
        else:
            clusters.append(cur); cur = [n]; t0 = t2s(n[0])
    clusters.append(cur)

    ps = sorted(n[2] for n in ns)
    lo_p = ps[int(len(ps) * 0.10)]
    hi_p = ps[int(len(ps) * 0.95)]
    rng = max(1.0, float(hi_p - lo_p))

    # centro de registro movil: la melodia se queda en la mitad alta local
    cands = []
    for ci, cl in enumerate(clusters):
        vmax = max(n[3] for n in cl)
        keep = [n for n in cl if n[3] >= 0.6 * vmax]   # fuera armonicos flojos
        if not keep:
            keep = cl
        keep.sort(key=lambda n: -n[2])
        seen = {}
        for n in keep[:6]:
            if n[2] not in seen:
                seen[n[2]] = n
        cl2 = list(seen.values())
        em = []
        for n in cl2:
            e = (0.95 * clamp((n[2] - lo_p) / rng, 0, 1)
                 + 0.80 * (n[3] / max(1, vmax))
                 + 0.55 * clamp((t2s(n[1]) - t2s(n[0])) / 0.25, 0, 1))
            em.append((n, e))
        cands.append(em)

    # Viterbi: penaliza los saltos grandes
    prev = [(e, None) for _, e in cands[0]]
    back = [[None] * len(cands[0])]
    for ci in range(1, len(cands)):
        cur_sc = []; bk = []
        for j, (n, e) in enumerate(cands[ci]):
            best, bi = None, 0
            for i, (sc, _) in enumerate(prev):
                q = cands[ci - 1][i][0][2]
                v = sc + e - leap * min(abs(n[2] - q), 24)
                if best is None or v > best:
                    best, bi = v, i
            cur_sc.append((best, bi)); bk.append(bi)
        prev = cur_sc; back.append(bk)

    j = max(range(len(prev)), key=lambda i: prev[i][0])
    path = [j]
    for ci in range(len(cands) - 1, 0, -1):
        j = back[ci][j]
        path.append(j)
    path.reverse()
    return [list(cands[ci][j][0]) for ci, j in enumerate(path)]

# ---------------- limpieza ----------------
def cleanup(mel, t2s, min_ioi=0.075, min_dur=0.055, merge_gap=0.03):
    mel = sorted(mel, key=lambda n: (n[0], -n[2]))
    # sin solapes
    res = []
    for nt in mel:
        if res and nt[0] < res[-1][1]:
            if nt[0] <= res[-1][0]:
                if nt[2] > res[-1][2]:
                    res[-1] = nt
                continue
            res[-1][1] = nt[0]
        if res and res[-1][1] <= res[-1][0]:
            res.pop()
        res.append(nt)
    # adornos demasiado rapidos: quedarse con la mas aguda
    out = []
    for nt in res:
        if out:
            prev = out[-1]
            if t2s(nt[0]) - t2s(prev[0]) < min_ioi:
                if nt[2] > prev[2]:
                    prev[1] = max(prev[1], nt[1]); prev[2] = nt[2]; prev[3] = nt[3]
                else:
                    prev[1] = max(prev[1], nt[1])
                continue
            # solo fusionar fragmentos partidos, nunca notas repetidas reales
            if (nt[2] == prev[2] and t2s(nt[0]) - t2s(prev[1]) < merge_gap
                    and t2s(nt[1]) - t2s(nt[0]) < 0.06):
                prev[1] = max(prev[1], nt[1])
                continue
        out.append(nt)
    # duracion minima (sin invadir la siguiente)
    for i, nt in enumerate(out):
        dur = t2s(nt[1]) - t2s(nt[0])
        if dur <= 0: dur = 1e-4
        if dur < min_dur:
            grow = int((nt[1] - nt[0]) * (min_dur / dur)) or 1
            end = nt[0] + grow
            if i + 1 < len(out):
                end = min(end, out[i + 1][0])
            nt[1] = max(nt[1], end, nt[0] + 1)
    return out

LO, HI = 48, 84  # C3 - C6

def fit_range(mel):
    if not mel: return mel
    ps = [n[2] for n in mel]
    best, bs = 0, None
    for sh in range(-4, 5):
        inr = sum(1 for p in ps if LO <= p + 12 * sh <= HI)
        sc = (inr, -abs(sh))   # entre los que caben, el menor transporte
        if bs is None or sc > bs:
            bs, best = sc, sh
    for n in mel:
        p = n[2] + 12 * best
        while p < LO: p += 12
        while p > HI: p -= 12
        n[2] = int(clamp(p, 0, 127))
    return mel

# ---------------- escritura ----------------
def build_midi(div, tempos, mel, tsig):
    ev = []
    if tsig:
        ev.append((0, 0, b'\xFF\x58' + write_vlq(len(tsig)) + bytes(tsig)))
    for tk, us in tempos:
        ev.append((tk, 0, b'\xFF\x51\x03' + struct.pack('>I', us)[1:]))
    ev.append((0, 0, bytes([0xC0, 0])))
    for st, en, p, vel in mel:
        v = int(clamp(int(vel * 0.75) + 32, 70, 112))
        ev.append((en, 1, bytes([0x80, p & 0x7F, 0])))
        ev.append((st, 2, bytes([0x90, p & 0x7F, v])))
    ev.sort(key=lambda x: (x[0], x[1]))
    body = bytearray(); last = 0
    for tk, _, bs in ev:
        body += write_vlq(max(0, tk - last)); body += bs
        last = tk
    body += write_vlq(0) + b'\xFF\x2F\x00'
    return (b'MThd' + struct.pack('>IHHH', 6, 0, 1, div)
            + b'MTrk' + struct.pack('>I', len(body)) + bytes(body))

# ---------------- proceso ----------------
def process(path, outpath, verbose=False):
    fmt, div, tracks = parse_midi(path)
    if div == 0: div = 480
    tempos = build_tempo_map(tracks, div)
    t2s = make_tick2sec(tempos, div)
    groups = {k: v for k, v in collect_groups(tracks).items()
              if k[1] != 9 and v['notes']}
    if not groups:
        return None
    end_tick = max(n[1] for g in groups.values() for n in g['notes'])
    song_dur = max(0.05, t2s(end_tick))

    stats, scores = {}, {}
    for k, g in groups.items():
        s = group_stats(g, t2s, song_dur)
        if not s: continue
        stats[k] = s
        scores[k] = score_group(k, g, s)
    if not scores:
        return None

    prim = max(scores, key=lambda k: scores[k])
    # pistas utiles para rellenar huecos (ni bajo, ni pad denso)
    usable = [k for k in scores
              if stats[k]['meanP'] >= 48 and stats[k]['avgdur'] <= 1.6
              and scores[k] > scores[prim] - 3.0]
    if prim not in usable:
        usable.append(prim)

    pn = groups[prim]['notes']
    onset_rate = len({n[0] for n in pn}) / max(0.05, t2s(max(n[1] for n in pn))
                                               - t2s(min(n[0] for n in pn)))
    dense = onset_rate > 11.0
    if dense:
        mel = dense_melody(gate_artifacts(pn, t2s), t2s, target_rate=5.5, leap=0.16)
    else:
        mel = skyline(pn)

    # relleno de huecos largos
    others = [n for k in usable if k != prim for n in groups[k]['notes']]
    if others:
        fill_src = skyline(others)
        gaps = []
        GAP = 1.2
        if mel:
            if t2s(mel[0][0]) > GAP:
                gaps.append((0, mel[0][0]))
            for a, b in zip(mel, mel[1:]):
                if t2s(b[0]) - t2s(a[1]) > GAP:
                    gaps.append((a[1], b[0]))
            if song_dur - t2s(mel[-1][1]) > GAP:
                gaps.append((mel[-1][1], end_tick))
        else:
            gaps.append((0, end_tick))
        for gs, ge in gaps:
            for nt in fill_src:
                if nt[1] <= gs or nt[0] >= ge:
                    continue
                mel.append([max(nt[0], gs), min(nt[1], ge), nt[2], nt[3]])

    raw_mel = [list(n) for n in mel]
    mel = cleanup(mel, t2s)
    # si venimos de aplastar acordes, limitar la densidad hasta que sea tocable
    if dense:
        pass
    elif stats[prim]['poly'] > 2.5:
        ioi = 0.075
        while mel and ioi < 0.20:
            dur = max(0.05, t2s(max(n[1] for n in mel)))
            if len(mel) / dur <= 5.5:
                break
            ioi += 0.035
            mel = cleanup([list(n) for n in raw_mel], t2s, min_ioi=ioi)
    mel = [n for n in mel if n[1] > n[0]]
    if not mel:
        return None
    mel = fit_range(mel)

    tsig = None
    for tr in tracks:
        for e in tr:
            if e[1] == 'meta' and e[2] == 0x58 and e[0] == 0:
                tsig = e[3]; break
        if tsig: break

    open(outpath, 'wb').write(build_midi(div, tempos, mel, tsig))
    total_in = sum(len(g['notes']) for g in groups.values())
    info = {
        'in': total_in, 'out': len(mel),
        'lo': min(n[2] for n in mel), 'hi': max(n[2] for n in mel),
        'dur': t2s(max(n[1] for n in mel)),
        'prim': '%s tr%d ch%d' % (groups[prim]['name'][:18] or '-', prim[0], prim[1]),
        'dens': len(mel) / max(0.05, t2s(max(n[1] for n in mel))),
        'dense': dense, 'onset_rate': onset_rate,
    }
    return info

if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == '--one':
        inp, outp = sys.argv[2], sys.argv[3]
        d = os.path.dirname(outp)
        if d: os.makedirs(d, exist_ok=True)
        try:
            r = process(inp, outp)
        except Exception as ex:
            print('ERROR: %r' % (ex,)); sys.exit(1)
        if r is None:
            print('Sin notas utilizables; no se ha generado nada.'); sys.exit(2)
        print('OK  %d -> %d notas  |  %.1f notas/s  |  rango MIDI %d-%d  |  %.1fs'
              % (r['in'], r['out'], r['dens'], r['lo'], r['hi'], r['dur']))
        print('Pista melodica usada: %s' % r['prim'])
        print('Guardado en: %s' % outp)
        sys.exit(0)
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, '*.mid')))
    print('archivos: %d' % len(files))
    ok = 0
    for f in files:
        name = os.path.basename(f)
        try:
            r = process(f, os.path.join(dst, name))
            if r is None:
                print('%-30s SIN NOTAS' % name)
            else:
                ok += 1
                print('%-30s %6d -> %5d  %4.1f n/s  rango %2d-%2d  %6.1fs %s [%s]'
                      % (name, r['in'], r['out'], r['dens'], r['lo'], r['hi'],
                         r['dur'], 'DENSO' if r['dense'] else '     ', r['prim']))
        except Exception as ex:
            print('%-30s ERROR: %r' % (name, ex))
    print('correctos: %d/%d' % (ok, len(files)))
