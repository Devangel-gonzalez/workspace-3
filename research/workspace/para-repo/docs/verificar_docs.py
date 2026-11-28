#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verificar_docs.py — comprobaciones mecánicas de coherencia SRS / TDD / CHECKLIST.

No edita nada. Sale con código 1 si alguna comprobación falla.
Pensado para reejecutarse al cerrar cada fase de implementación (DIARIO-DESARROLLO.md §0).

Uso:  python3 verificar_docs.py [ruta_repo]
      ruta_repo por defecto: ./repo
"""
import io
import os
import re
import sys
from collections import Counter, defaultdict

TDD = "TDD-PLAYBLAST-001.md"
SRS = "SRS.md"
CK = "CHECKLIST-IMPLEMENTACION.md"
REPO = sys.argv[1] if len(sys.argv) > 1 else "repo"

fails = []


def read(p):
    return io.open(p, encoding="utf-8").read()


def check(name, ok, detail=""):
    print("  [%s] %s%s" % ("OK" if ok else "!!", name, (" — " + detail) if detail else ""))
    if not ok:
        fails.append(name)


def tables(lines):
    """Devuelve (n_tablas, [(linea, esperado, visto)]) con las filas desalineadas."""
    i = 0
    n = 0
    bad = []
    while i < len(lines):
        a = lines[i]
        b = lines[i + 1] if i + 1 < len(lines) else ""
        if a.startswith("|") and b.startswith("|") and set(b.replace("|", "").replace(" ", "")) <= set("-:") and b.replace("|", "").strip():
            n += 1
            h = a.count("|")
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                if lines[j].count("|") != h:
                    bad.append((j + 1, h, lines[j].count("|")))
                j += 1
            i = j
        else:
            i += 1
    return n, bad


def sections(text):
    """Encabezados y puntos numerados. Los §7.x del SRS son listas, no encabezados."""
    S = set()
    for l in text.split("\n"):
        m = re.match(r"^#{2,6}\s+(\d+(?:\.\d+)*)", l)
        if m:
            S.add(m.group(1))
        m = re.match(r"^\s*(\d+\.\d+)[\.\s]", l)
        if m:
            S.add(m.group(1))
    return S


def phase_table(path, start):
    lines = read(path).split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith(start))
    out = {}
    started = False
    for l in lines[i:]:
        if l.startswith("|"):
            started = True
            m = re.match(r"\|\s*\*{0,2}(\d+[a-z]?)\*{0,2}\s*\|(.+)", l)
            if m:
                ex = set()
                for base, suf in re.findall(r"\b(D-\d+|DD-\d+|X-\d+)([a-z]?(?:/[a-z])*)", m.group(2)):
                    if not suf:
                        ex.add(base)
                    else:
                        for s2 in suf.split("/"):
                            ex.add(base + s2)
                out[m.group(1)] = ex
        elif started:
            break
    return out


t, s, c = read(TDD), read(SRS), read(CK)

print("=" * 74)
print("1. Definiciones duplicadas de ID (regla de fuente única, TDD §0.5)")
print("=" * 74)
defs = defaultdict(list)
for n, l in enumerate(t.split("\n"), 1):
    m = re.match(r"\|\s*\*{0,2}([A-Z][A-Z0-9]*-\d+[a-z]?)\*{0,2}\s*\|", l)
    if m:
        defs[m.group(1)].append(n)
dups = {k: v for k, v in defs.items() if len(v) > 1}
check("IDs con una sola definición", not dups, str(dups) if dups else "%d IDs" % len(defs))

print()
print("=" * 74)
print("2. Citas de código archivo.py:línea")
print("=" * 74)
tot = ok = 0
bad = []
for m in re.finditer(r"`?([a-z_0-9]+\.py):(\d+)(?:-(\d+))?", t):
    f, a, b = m.group(1), int(m.group(2)), m.group(3)
    hits = []
    for root, _, files in os.walk(REPO):
        if f in files:
            hits.append(os.path.join(root, f))
    if not hits:
        continue
    tot += 1
    n = len(io.open(hits[0], encoding="utf-8", errors="replace").read().split("\n"))
    hi = int(b) if b else a
    if 1 <= a <= hi <= n:
        ok += 1
    else:
        bad.append("%s:%s" % (f, m.group(0).split(":")[1]))
check("todas las citas dentro de rango", tot == ok, "%d/%d" % (ok, tot) + (" · " + str(bad) if bad else ""))

print()
print("=" * 74)
print("3. Alineación de tablas Markdown")
print("=" * 74)
for p in (TDD, SRS, CK):
    n, bad = tables(read(p).split("\n"))
    check(p, not bad, "%d tablas" % n + (" · filas %s" % [b[0] for b in bad] if bad else ""))

print()
print("=" * 74)
print("4. Orden de implementación: TDD §10.10 vs CHECKLIST §19")
print("=" * 74)
T = phase_table(TDD, "### 10.10 Orden")
C = phase_table(CK, "| Fase | Contenido | IDs |")
dif = []
for k in sorted(set(T) | set(C), key=lambda x: (int(re.match(r"\d+", x).group()), x)):
    a, b = T.get(k, set()), C.get(k, set())
    if a - b or b - a:
        dif.append((k, sorted(a - b), sorted(b - a)))
check("misma colocación de decisiones", not dif and len(T) == len(C),
      "%d fases" % len(T) + (" · %s" % dif if dif else ""))

print()
print("=" * 74)
print("5. Coherencia de versión")
print("=" * 74)
vt = re.search(r"\| Versión del documento\s*\|\s*\*\*([\d.]+)\*\*", t)
vt = vt.group(1) if vt else "?"
check("TDD encabezado / historial / footer", t.count("| **%s** |" % vt) >= 1 and ("v%s._" % vt) in t, "v" + vt)
vc = re.search(r"\*\*Versión ([\d.]+)", c)
vc = vc.group(1) if vc else "?"
check("CHECKLIST encabezado / footer", ("checklist v%s." % vc) in c, "v" + vc)
check("el checklist cita el TDD vigente", ("TDD v%s" % vt) in c, "TDD v" + vt)

print()
print("=" * 74)
print("6. Cobertura de IDs normativos en el checklist")
print("=" * 74)
fam = {"D", "DD", "KI", "VP", "P", "DEF", "M", "U", "E", "X", "CT", "INV", "H"}
ids = set()
for p in (SRS, TDD):
    for l in read(p).split("\n"):
        m = re.match(r"\|\s*\*{0,2}([A-Z][A-Z0-9]*)-(\d+[a-z]?)\*{0,2}\s*\|", l)
        if not m:
            continue
        f, n = m.group(1), m.group(2)
        if f == "A" and not n.startswith("0"):
            continue
        if f in fam or f == "A":
            ids.add(f + "-" + n)
miss = sorted(i for i in ids if i not in c)
check("0 IDs normativos sin fila", not miss, "%d IDs" % len(ids) + (" · faltan %s" % miss if miss else ""))

print()
print("=" * 74)
print("7. Deuda de referencias §x.y ambiguas (informativo, no falla)")
print("=" * 74)
ST, SS = sections(t), sections(s)
per = Counter()
top = Counter()
cur = "0"
for l in t.split("\n"):
    m = re.match(r"^#{2,4}\s+(\d+)", l)
    if m:
        cur = m.group(1)
    for r in re.finditer(r"§(\d+\.\d+)(?!\.?\d)", l):
        if l[max(0, r.start() - 4):r.start()].endswith("SRS "):
            continue
        k = r.group(1)
        if k in ST and k in SS:
            per[cur] += 1
            top[k] += 1
tot_amb = sum(per.values())
print("  ambiguas: %d · por sección: %s" % (tot_amb, per.most_common(5)))
print("  más frecuentes: %s" % top.most_common(5))
decl = re.search(r"contiene \*\*(\d+) apariciones ambiguas\*\*", t)
if decl:
    check("la cifra declarada en §0.4 coincide con la medida", int(decl.group(1)) == tot_amb,
          "declaradas %s · medidas %d" % (decl.group(1), tot_amb))

print()
print("=" * 74)
print("8. Recuento de estados del checklist (criterio explícito)")
print("=" * 74)
# Criterio: fila cuya 1a celda es un identificador (letras-dígitos o letras-letras,
# p.ej. PKU-UI) y cuya 3a celda empieza por un emoji de estado. Se excluye §15
# (las VP no llevan estado en esa columna) y las filas sin identificador.
EMO = ["✅", "🛡️", "🟡", "❌", "⛔", "⚪", "🔍", "🔵", "🟣", "📄"]
IDRE = re.compile(r"^\*{0,2}[A-Z][A-Z0-9]*-[A-Z0-9]+")
sec = 0
cnt = Counter()
for l in c.split("\n"):
    m = re.match(r"^## (\d+)\.", l)
    if m:
        sec = int(m.group(1))
    if not l.startswith("|") or sec == 15:
        continue
    cells = [x.strip() for x in l.strip("|").split("|")]
    if len(cells) < 3 or not IDRE.match(cells[0]):
        continue
    st = next((e for e in EMO if cells[2].startswith(e) or cells[2].startswith("**" + e)), None)
    if st:
        cnt[st] += 1
print("  medido: %s · total %d" % (dict(cnt), sum(cnt.values())))
for emo, name in [("✅", "Hecho"), ("🛡️", "Protegido"), ("🟡", "Parcial"), ("❌", "Falta"),
                  ("⛔", "Sin soporte"), ("⚪", "Aceptado"), ("🔵", "PKU"), ("🟣", "FUT"), ("📄", "Doc")]:
    d = re.search(r"\| " + emo + r" \*\*" + name + r"\*\* \| \*{0,2}(\d+)\*{0,2} \|", c)
    if d:
        check("%s %s" % (emo, name), int(d.group(1)) == cnt[emo],
              "declarado %s · medido %d" % (d.group(1), cnt[emo]))
dt = re.search(r"\| \*\*Total\*\* \| \*\*(\d+)\*\* \| (\d+) filas de trabajo \+ (\d+) `VP` \+ (\d+) histó", c)
if dt:
    tot, work, vp, hist = map(int, dt.groups())
    check("total = trabajo + VP + históricas", tot == work + vp + hist, "%d = %d+%d+%d" % (tot, work, vp, hist))
    check("filas de trabajo declaradas = medidas", work == sum(cnt.values()),
          "declaradas %d · medidas %d" % (work, sum(cnt.values())))
    nvp = len(re.findall(r"^\| \*{0,2}VP-\d+", c, re.M))
    check("filas VP declaradas = medidas", vp == nvp, "declaradas %d · medidas %d" % (vp, nvp))

print()
print("=" * 74)
print(("TODO CORRECTO" if not fails else "FALLOS: %s" % fails))
print("=" * 74)
sys.exit(1 if fails else 0)
