"""Coolant properties for the Phase 1 comparison.

AC-110: AmpCool AC-110 synthetic-hydrocarbon dielectric coolant.
    Source: Engineered Fluids TDS DOC.ID AC1XX-ENG-TDS-20260505 (refs/datasheets/AmpCool_AC-1XX_TDS_2026-06.pdf).
    Tabulated at 0/40/100 degC (k, cp, kinematic viscosity); density 0.82 g/cc at 15.6 degC, volumetric CTE 0.00067 1/degC.
    Viscosity: ASTM D341 (Walther), piecewise through the datasheet points: 0/40 degC below 40 degC, 40/100 degC above
    (D93, 12-02: the 40/100 line over-predicts the 0 degC value of every AmpCool grade, AC-110 by +4.9 %; family check in
    `report/phase2/component_remodel/component_remodel_notes.typ`, Family checks).  Exact at 0, 40, 100 degC; extrapolated outside 0-100 degC.
WEG 50/50: Osman et al. 2024, Table 1 (constant properties; the paper's WEG reference at ~65 degC inlet).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math

T_TAB = (0.0, 40.0, 100.0)
AC110 = dict(k=(0.1382, 0.1359, 0.1325), cp=(2060.8, 2212.1, 2439.0), nu_cSt=(41.10, 8.11, 2.22),
             rho15=820.0, beta=0.00067, dielectric_kV_2mm=">60", flash_C=193, pour_C=-57)
WEG = dict(rho=1048.0, k=0.42, cp=3519.0, mu=0.0012)


def _lin(T, ys):
    """Piecewise-linear interpolation (linear extrapolation outside 0-100 degC)."""
    i = 0 if T <= T_TAB[1] else 1
    x0, x1, y0, y1 = T_TAB[i], T_TAB[i + 1], ys[i], ys[i + 1]
    return y0 + (y1 - y0) * (T - x0) / (x1 - x0)


def _walther(nu1, T1, nu2, T2):
    """ASTM D341: log10(log10(nu+0.7)) = A - B*log10(T_K). Returns nu(T_C) in cSt."""
    f = lambda nu: math.log10(math.log10(nu + 0.7))
    B = (f(nu1) - f(nu2)) / (math.log10(T2 + 273.15) - math.log10(T1 + 273.15))
    A = f(nu1) + B * math.log10(T1 + 273.15)
    return lambda T: 10 ** (10 ** (A - B * math.log10(T + 273.15))) - 0.7


_nu_hot = _walther(AC110["nu_cSt"][1], 40.0, AC110["nu_cSt"][2], 100.0)
_nu_cold = _walther(AC110["nu_cSt"][0], 0.0, AC110["nu_cSt"][1], 40.0)
_nu_ac110 = lambda T: _nu_cold(T) if T < 40.0 else _nu_hot(T)


def ac110(T):
    """Properties of AmpCool AC-110 at T [degC], SI units."""
    rho = AC110["rho15"] / (1 + AC110["beta"] * (T - 15.6))
    k = _lin(T, AC110["k"])
    cp = _lin(T, AC110["cp"])
    mu = _nu_ac110(T) * 1e-6 * rho
    return dict(rho=rho, k=k, cp=cp, mu=mu, nu=mu / rho, Pr=mu * cp / k)


def weg(T=65.0):
    p = dict(WEG)
    p.update(nu=p["mu"] / p["rho"], Pr=p["mu"] * p["cp"] / p["k"])
    return p


# AC-122 (lower-viscosity grade, same datasheet). Its c_p column is printed in J/kgK (2060.8 ...) while the others use kJ/kgK;
# the values are identical to AC-110's, so the same J/kgK numbers are used.
AC122 = dict(k=(0.1383, 0.1359, 0.1325), cp=(2060.8, 2212.1, 2439.0), nu_cSt=(18.99, 5.02, 1.70), rho15=790.0, beta=0.00066)
_nu_ac122 = _walther(AC122["nu_cSt"][1], 40.0, AC122["nu_cSt"][2], 100.0)


def ac122(T):
    rho = AC122["rho15"] / (1 + AC122["beta"] * (T - 15.6))
    k, cp = _lin(T, AC122["k"]), _lin(T, AC122["cp"])
    mu = _nu_ac122(T) * 1e-6 * rho
    return dict(rho=rho, k=k, cp=cp, mu=mu, nu=mu / rho, Pr=mu * cp / k)


def props(fluid, T):
    """Uniform accessor: fluid in {'AC-110', 'AC-122', 'WEG'}."""
    return {"AC-110": ac110, "AC-122": ac122, "WEG": weg}[fluid](T)


if __name__ == "__main__":
    nu0 = _nu_ac110(0.0)
    print(f"Check: D341 fit predicts nu(0 C) = {nu0:.1f} cSt vs datasheet 41.10 cSt "
          f"({100 * (nu0 - 41.10) / 41.10:+.1f}%)")
    print("\nAC-110 properties")
    print("| T [C] | rho [kg/m3] | k [W/mK] | cp [J/kgK] | mu [mPa s] | nu [cSt] | Pr |")
    print("|---|---|---|---|---|---|---|")
    for T in (25, 40, 65, 80, 100):
        p = ac110(T)
        print(f"| {T} | {p['rho']:.0f} | {p['k']:.4f} | {p['cp']:.0f} | {p['mu'] * 1e3:.2f} | {p['nu'] * 1e6:.2f} | {p['Pr']:.1f} |")
    a, w = ac110(65.0), weg()
    print("\nAC-110 / WEG(50/50) at 65 C")
    for key in ("k", "mu", "Pr"):
        print(f"  {key:3s}: {a[key]:.4g} / {w[key]:.4g} = {a[key] / w[key]:.2f}x")
    print(f"  rho*cp: {a['rho'] * a['cp']:.3g} / {w['rho'] * w['cp']:.3g} = {a['rho'] * a['cp'] / (w['rho'] * w['cp']):.2f}x")
