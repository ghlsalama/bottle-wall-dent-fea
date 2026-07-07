#!/usr/bin/env python3
"""Generate two CalculiX input decks for a dent-resistance proof FEA:
a flat panel and a corrugated ('motif') panel. Same size, thickness,
material, clamped edges, and central patch load — only the geometry differs.

Linear-elastic (robust, converges instantly). The point of the demo is the
comparison: under the same load the corrugated panel deflects less, i.e. the
motif raises dent resistance. (A full production run adds plasticity + impact.)
"""
import math, os

NX = NY = 20          # element divisions
L = 50.0              # panel side, mm (a patch of bottle wall)
THICK = 0.5           # wall thickness, mm (stainless)
LAM = 10.0            # corrugation wavelength, mm (5 waves across)
AMP = 1.5             # corrugation amplitude, mm
LOAD = -10.0          # central dent load, N (small -> linear range)

DX = L / NX
DY = L / NY


def nid(i, j):
    return j * (NX + 1) + i + 1


def make_inp(path, corrugate):
    lines = ["*HEADING",
             f"{'Corrugated' if corrugate else 'Flat'} panel dent test — SS304, {THICK} mm",
             "*NODE"]
    for j in range(NY + 1):
        for i in range(NX + 1):
            x, y = i * DX, j * DY
            z = AMP * math.sin(2 * math.pi * x / LAM) if corrugate else 0.0
            lines.append(f"{nid(i,j)}, {x:.4f}, {y:.4f}, {z:.4f}")
    lines.append("*ELEMENT, TYPE=S4R")
    for j in range(NY):
        for i in range(NX):
            eid = j * NX + i + 1
            n1 = nid(i, j); n2 = nid(i + 1, j); n3 = nid(i + 1, j + 1); n4 = nid(i, j + 1)
            lines.append(f"{eid}, {n1}, {n2}, {n3}, {n4}")
    lines.append("*ELSET, ELSET=ALL, GENERATE")
    lines.append(f"1, {NX*NY}, 1")
    edges = [nid(i, j) for j in range(NY + 1) for i in range(NX + 1)
             if i == 0 or i == NX or j == 0 or j == NY]
    lines.append("*NSET, NSET=EDGES")
    for k in range(0, len(edges), 12):
        lines.append(", ".join(str(n) for n in edges[k:k + 12]))
    lines += ["*SHELL SECTION, ELSET=ALL, MATERIAL=SS", f"{THICK}",
              "*MATERIAL, NAME=SS", "*ELASTIC", "193000., 0.29",
              "*BOUNDARY", "EDGES, 1, 6"]
    lines.append("*STEP")
    lines.append("*STATIC")
    lines.append("1., 1.")                   # single increment (linear elastic)
    patch = [nid(i, j) for i in (NX // 2 - 1, NX // 2, NX // 2 + 1)
                        for j in (NY // 2 - 1, NY // 2, NY // 2 + 1)]
    lines.append("*CLOAD")
    for n in patch:
        lines.append(f"{n}, 3, {LOAD / len(patch)}")
    lines.append("*NODE FILE")
    lines.append("U")
    lines.append("*NODE PRINT")
    lines.append("U")
    lines.append("*END STEP")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {path}  ({NX*NY} elements)")


here = os.path.dirname(os.path.abspath(__file__))
make_inp(os.path.join(here, "flat.inp"), False)
make_inp(os.path.join(here, "corr.inp"), True)
