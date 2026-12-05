"""Heat-transfer and pressure-drop correlations used in the Phase 1 models.

Every function names its source. Validity ranges are returned as warnings (list of str) instead of being enforced,
so extrapolation is visible in the results.

Sources
- Martin, H. (1977) Adv. Heat Transfer 13:1-60, as given in Incropera et al., Fundamentals of Heat and Mass Transfer
  (single round nozzle, area-averaged): Nu/Pr^0.42 = G(r/D, H/D) * 2 Re^0.5 (1 + 0.005 Re^0.55)^0.5,
  G = (D/r)(1 - 1.1 D/r) / (1 + 0.1 (H/D - 6) D/r);  2000<=Re<=4e5, 2<=H/D<=12, 2.5<=r/D<=7.5.
- Zukauskas, A. (1972) Adv. Heat Transfer 8, as given in Incropera (tube banks / single cylinder):
  Nu = C2 * C Re_max^m Pr^0.36 (Pr/Pr_s)^0.25, 0.7<=Pr<=500.
- Gaddis, E.S., Gnielinski, V. (1985) Chem. Eng. Process. 19:39-49 (VDI Heat Atlas): pressure drop in tube bundles,
  laminar + turbulent blend, staggered arrangement.
- Stephan (1959) via Shah & London (1978): mean Nu for simultaneously developing laminar flow between parallel
  plates at constant wall temperature: Nu_m = 7.55 + 0.024 X^-1.14 / (1 + 0.0358 Pr^0.17 X^-0.64), X = L/(D_h Re Pr).
- Cooper, M.G. (1984) Adv. Heat Transfer 16 (nucleate boiling): h = 55 p_r^0.12 (-log10 p_r)^-0.55 M^-0.5 q''^0.67.
- Zuber, N. (1959) pool-boiling CHF: q_CHF = 0.131 h_fg rho_v^0.5 [sigma g (rho_l - rho_v)]^0.25.
- Fin efficiency, straight fin with adiabatic tip: eta = tanh(mL)/(mL), m = sqrt(h P / (k A_c)).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math


def martin_single_round(Re, Pr, H_D, r_D):
    warn = []
    if not 2000 <= Re <= 4e5:
        warn.append(f"Martin: Re={Re:.0f} outside 2000-4e5")
    if not 2 <= H_D <= 12:
        warn.append(f"Martin: H/D={H_D:.2f} outside 2-12")
    if not 2.5 <= r_D <= 7.5:
        warn.append(f"Martin: r/D={r_D:.2f} outside 2.5-7.5")
    Dr = 1.0 / r_D
    G = Dr * (1 - 1.1 * Dr) / (1 + 0.1 * (H_D - 6) * Dr)
    F1 = 2 * Re ** 0.5 * (1 + 0.005 * Re ** 0.55) ** 0.5
    return G * F1 * Pr ** 0.42, warn


_C2_ROWS = [(1, 0.64), (2, 0.76), (3, 0.84), (4, 0.89), (5, 0.92), (7, 0.95), (10, 0.97), (13, 0.98), (16, 0.99), (20, 1.0)]


def _row_correction(NL):
    if NL >= 20:
        return 1.0
    for (n0, c0), (n1, c1) in zip(_C2_ROWS, _C2_ROWS[1:]):
        if n0 <= NL <= n1:
            return c0 + (c1 - c0) * (NL - n0) / (n1 - n0)
    return 0.64


def zukauskas_staggered(Re_max, Pr, Pr_s, ST, SL, NL):
    """Average Nu_D for a staggered pin bank (Incropera Table 7.5 + single-cylinder band for 1e2-1e3)."""
    warn = []
    if Re_max < 10:
        warn.append(f"Zukauskas: Re_max={Re_max:.1f} < 10 (extrapolated)")
    if Re_max < 100:
        C, m = 0.90, 0.40
    elif Re_max < 1000:
        C, m = 0.51, 0.50          # 'approximate as single (isolated) cylinder'
    else:
        C, m = 0.35 * (ST / SL) ** 0.2, 0.60
    if not 0.7 <= Pr <= 500:
        warn.append(f"Zukauskas: Pr={Pr:.0f} outside 0.7-500")
    nu = _row_correction(NL) * C * Re_max ** m * Pr ** 0.36 * (Pr / Pr_s) ** 0.25
    return nu, warn


def staggered_vmax(V, d, ST, SL):
    """Max velocity in a staggered bank (Incropera): diagonal or transverse gap, whichever is smaller."""
    SD = math.hypot(SL, ST / 2)
    if SD < (ST + d) / 2:
        return V * ST / (2 * (SD - d))
    return V * ST / (ST - d)


def gaddis_gnielinski_dp(w_e, d, ST, SL, NR, rho, mu, mu_w):
    """Pressure drop across NR rows of a staggered bank. w_e: velocity in the narrowest cross-section."""
    a, b = ST / d, SL / d
    c = math.hypot(a / 2, b)
    Re = rho * w_e * d / mu
    k4 = 4 * a * b / math.pi - 1
    xi_lam = 280 * math.pi * ((b ** 0.5 - 0.6) ** 2 + 0.75) / (Re * k4 * c ** 1.6)
    xi_tur = 2.5 + 1.2 / (a - 0.85) ** 1.08 + 0.4 * (b / a - 1) ** 3 - 0.01 * (a / b - 1) ** 3
    f_l = (mu_w / mu) ** (0.57 / (k4 * Re) ** 0.25)
    f_t = (mu_w / mu) ** 0.14
    xi = xi_lam * f_l + xi_tur * f_t * (1 - math.exp(-(Re + 200) / 1000))
    return xi * NR * rho * w_e ** 2 / 2


def stephan_parallel_plates(Re, Pr, L, Dh):
    X = L / (Dh * Re * Pr)
    return 7.55 + 0.024 * X ** -1.14 / (1 + 0.0358 * Pr ** 0.17 * X ** -0.64)


def fin_eff(h, P, Ac, k, L):
    mL = math.sqrt(h * P / (k * Ac)) * L
    return math.tanh(mL) / mL if mL > 1e-9 else 1.0


def cooper(p_r, M_kg_kmol, q_flux):
    return 55 * p_r ** 0.12 * (-math.log10(p_r)) ** -0.55 * M_kg_kmol ** -0.5 * q_flux ** 0.67


def zuber_chf(h_fg, rho_l, rho_v, sigma, g=9.81):
    return 0.131 * h_fg * rho_v ** 0.5 * (sigma * g * (rho_l - rho_v)) ** 0.25
