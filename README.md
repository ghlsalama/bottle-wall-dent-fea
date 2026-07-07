# Bottle Wall Dent-Resistance FEA

Finite-element comparison of a **flat** vs a **corrugated "motif"** outer wall for a
double-wall vacuum bottle. The goal: prove (quantitatively) that a surface motif makes
the wall tougher to dent.

## Result

Under an identical indentor load, the **corrugated motif panel deflects ~68% less** than
the flat panel — i.e. the motif raises dent resistance roughly 3×.

| Panel (SS304, 0.5 mm, 50 mm, clamped) | Max dent depth |
|---|---|
| Flat | 0.0053 mm |
| **Corrugated motif** | **0.0017 mm** |

## Method

- **Solver:** CalculiX 2.23 (`ccx`), open-source structural FEA (Abaqus-compatible).
- **Element:** S4R 4-node shell, expanded to solids for output.
- **Material:** Stainless 304, E = 193 GPa, ν = 0.29 (linear-elastic demo; the model
  supports elastic–plastic + geometric nonlinearity for full permanent-dent runs).
- **Geometry:** 50 mm × 50 mm panel, 0.5 mm thick; corrugated variant has a sinusoidal
  motif (amplitude 1.5 mm, wavelength 10 mm → 5 waves across).
- **Boundary:** all four edges clamped.
- **Load:** central indentor load (3×3 patch) into the panel.
- **This demo is linear-elastic** to robustly show the stiffening effect. A production
  run adds plasticity + dynamic impact for true permanent dent depths.

## Files

- `gen.py` — generates both CalculiX input decks (`flat.inp`, `corr.inp`) from a mesh grid.
- `flat.inp` / `corr.inp` — the CalculiX models (run with `ccx -i flat` / `ccx -i corr`).
- `figures/` — deformed-shape renders (flat vs corrugated) + ParaView screenshots.

## Reproduce

```bash
python3 gen.py                 # writes flat.inp and corr.inp
ccx -i flat ; ccx -i corr      # solve both (CalculiX)
# results -> flat.frd / corr.frd (displacement fields)
```

Max out-of-plane displacement (dent depth) is read from the `U` displacement field in the
`.frd` output (e.g. via ParaView or `ccx2paraview` + `vtk`).
