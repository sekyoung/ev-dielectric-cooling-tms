"""Conduction stack: junction -> fin base, per SiC die (Phase 1, step 2).

Geometry & k: Osman et al. 2024 (refs/Osman_2024_JEP_...pdf), Section 3 and Table 1:
    six 5x5 mm SiC dies per module, Ag sinter 50 um, DBC = Cu 0.8 / Si3N4 0.32 / Cu 0.8 mm,
    k_Cu = 383.5, k_Si3N4 = 58, k_Ag-sinter = 247 W/mK. Die pitch: 2.54 mm gap (vertical), 11 mm gap (horizontal).
ASSUMED (no value in Osman): SiC die thickness 0.18 mm, k_SiC = 300 W/mK (SiC k is temperature dependent;
    ~300 W/mK is an assumed value near operating temperature). Both have a minor effect (<~6% of stack R''); verify with a die datasheet.

Spreading model: each layer is a square frustum whose side grows by 2*t*tan(theta) (theta = 45 deg, a common
power-module design assumption), capped at the die's unit cell (die + half of each gap). For a frustum with sides a1 -> a2,
R = t / (k * a1 * a2). R'' is reported per die area (25 mm^2) as R * A_die, the same normalisation as Osman's R''_th,j-f.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math

DIE = 5.0e-3                       # m, square die side
A_DIE = DIE ** 2
CELL = (DIE + 2.54e-3, DIE + 11e-3)  # m, unit cell per die (die + gaps); spreading capped here
THETA = math.radians(45.0)

# (name, thickness [m], k [W/mK], source)
DBC_STACK = [
    ("SiC die",   0.18e-3, 300.0, "ASSUMED"),
    ("Ag sinter", 0.05e-3, 247.0, "Osman T1"),
    ("Cu (top)",  0.80e-3, 383.5, "Osman T1"),
    ("Si3N4",     0.32e-3, 58.0,  "Osman T1"),
    ("Cu (base)", 0.80e-3, 383.5, "Osman T1"),
]


def ceramic_free_stack(t_spreader=2.0e-3):
    """Moreno-style variant: die sintered straight onto a thick Cu spreader (no ceramic). t_spreader is a design variable."""
    return [DBC_STACK[0], DBC_STACK[1], ("Cu spreader", t_spreader, 383.5, "design var.")]


def stack_resistance(stack, spreading=True):
    """Return list of (name, R''[mm^2K/W]) per layer and the side lengths at the fin base."""
    ax = ay = DIE
    rows = []
    for name, t, k, _src in stack:
        if spreading:
            # R = integral dz / (k * x(z) * y(z)), each side growing at 2*tan(theta) until capped by the unit cell.
            # For an uncapped square this equals the closed form t / (k * a_in * a_out).
            n = 400
            g = 2 * math.tan(THETA)
            R = sum(t / n / (k * min(ax + g * (i + 0.5) * t / n, CELL[0]) * min(ay + g * (i + 0.5) * t / n, CELL[1]))
                    for i in range(n))
            bx, by = min(ax + g * t, CELL[0]), min(ay + g * t, CELL[1])
        else:
            bx, by = ax, ay
            R = t / (k * ax * ay)
        rows.append((name, R * A_DIE * 1e6))
        ax, ay = bx, by
    return rows, (ax, ay)


def report(stack, label):
    for spreading in (False, True):
        rows, (ax, ay) = stack_resistance(stack, spreading)
        tot = sum(r for _, r in rows)
        tag = "45 deg spreading" if spreading else "1-D (no spreading)"
        print(f"\n{label} - {tag}: total R''_cond = {tot:.2f} mm^2K/W; fin-base footprint {ax*1e3:.2f} x {ay*1e3:.2f} mm")
        for name, r in rows:
            print(f"  {name:12s} {r:6.2f}  ({100*r/tot:4.1f}%)")


if __name__ == "__main__":
    report(DBC_STACK, "DBC stack (Osman)")
    for t in (1e-3, 2e-3, 3e-3):
        rows, _ = stack_resistance(ceramic_free_stack(t))
        print(f"\nCeramic-free, Cu spreader {t*1e3:.0f} mm (45 deg): total R''_cond = {sum(r for _, r in rows):.2f} mm^2K/W")
    print("\nNote: Osman's TOTAL junction-to-fluid R'' (SS, WEG) = 11.8 mm^2K/W, i.e. conduction + convection.")
