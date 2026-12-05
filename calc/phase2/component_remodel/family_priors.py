"""Family priors for the non-CFD component models (user 12-02): learn from the product family / physics what one datasheet
does not state, and say how well the model predicts a value it never saw (leave-one-out / hold-out checks).

Rule used throughout: fit no more parameters than there are independent data points; the rest comes from a physical law
(Walther, Poiseuille slip, Wilson torque, Nu ~ Re^m Pr^1/3, Cooper boiling, HI 9.6.7) or from family members of the same
kind.  The adopted results now live in component_models.py and fluids.py (D92, D93); this script reproduces the evidence and
the error bands of `report/phase2/component_remodel/component_remodel_notes.typ`, section Family checks (merged 12-02, D94).

Sections and sources
A. AC-110 viscosity: Walther (ASTM D341) fitted on two temperatures predicts the third, on all five AmpCool AC-1XX grades
   (refs/datasheets/AmpCool_AC-1XX_TDS_2026-06.pdf, 0/40/100 C) and on PAO base oils with a -40 C value: ExxonMobil
   SpectraSyn 6 datasheet (31.0 / 5.8 / 7800 cSt at 40 / 100 / -40 C, typical values), SpectraSyn 2 (5.0 / 1.7 / 252 cSt) and
   SpectraSyn 4 (19.0 / 4.1 / 2900 cSt), both ExxonMobil PDS 07/2019, ASTM D445 (D95, 12-03; the Palmer Holland listing of
   SpectraSyn 2 agreed).  AC-110 at 70 C: Kemerli & Moreno 2025 Table 1 (4.34 cSt) vs the 40/100 fit.  k and c_p linearity.
B. Positive-displacement (gerotor) pump: Schumacher et al. 2024, Appl. Sci. 14, 6723
   (refs/Schumacher_2024_ApplSci_gerotor-eop-cold-start.pdf), Fig. 7 measured flow and overall efficiency at 5 bar,
   30/60/90/110 C, 1000-5000 rpm, read from the PDF vector paths (exact, not by eye); pump Table A1 (1.4 L/min per
   1000 rpm, 31 mm outer gear, gaps 0.06/0.1/0.04 mm).  Oil viscosity NOT given: the paper's "standard lubricating oil"
   values nu(-30 C) ~ 5000 cSt, nu(100 C) ~ 10 cSt -> Walther (ASSUMED; bounds 8 and 12 cSt at 100 C).
   EMP OP40 / OP80 / OP3530 (refs/datasheets/EMP_OP80_QuickStartGuide.pdf; EMP is Concentric's e-pump brand): theoretical
   displacement and maximum flow -> volumetric-efficiency family range.
C. Centrifugal pump in AC-110: Hydraulic Institute ANSI/HI 9.6.7 (2010) viscosity correction (B parameter, C_Q, C_H,
   C_eta), SI form B = 16.5 nu^0.5 H^0.0625 / (Q^0.375 N^0.25) (nu cSt, H m, Q m3/h, N rpm), applied to the eP80 model.
D. Radiator: all HYDAC OK-ELD sizes 2-6 of the catalogue chart (refs/datasheets/Hydac_OK-ELD_E5805-3-08-16.html, embedded
   chart image, red-curve pixels; axes 0-200 L/min, 0-40 kW at dT 40 K) with each size's fan air flow from the same
   catalogue's technical-data table -> cross-flow (both unmixed) eps-NTU with finite C_air, 1/UA = 1/(A V^m) + 1/B_air,
   one oil-side exponent m shared by the family.  Oil side moved to AC-110 with h ~ k^2/3 (rho c_p)^1/3 nu^(1/3-m) V^m.
   ASSUMED: catalogue test oil rho 870, c_p 1900 (as radiator_catalogue.py), k 0.13, nu 30 cSt (the chart's dp basis;
   bound 20 cSt); air through the core = 0.8 x rated fan flow (bounds 0.6 / 1.0), air 1.15 kg/m3, 1007 J/kgK.
E. Chiller refrigerant side: Cooper (1984) nucleate boiling, h = 55 p_r^0.12 (-log10 p_r)^-0.55 M^-0.5 q^0.67 (smooth
   plate, R_p 1 um), which Longo (Int. J. Refrig. 35, 2012) found to reproduce R1234yf vaporisation in a BPHE.  R1234yf:
   p_c 3382 kPa, M 114.04, p_sat 316 / 439 kPa at 0 / 10 C (NIST-typical values, ln p vs 1/T interpolation).
F. Battery heat law across cells: the four Batemo Cell Explorer pages in refs/datasheets (BYD Blade 2.0 and C102F (LFP),
   LG E63B, Tesla 4680), same energy-balance heat extraction as component_models.fit_cell_heat; hold-out test: fit on the
   lower 3/4 of the current range, predict the top points (the Blade 2.0 loop needs 563 -> 662 A, x 1.18).
G. Inverter losses (datasheet part; T_j stays the module CFD): Wolfspeed 1200 V SiC modules CAB400M12XM3, EAB450M12XM3,
   CAB525F12XM3, CAB760M12HM3 (refs/datasheets/Wolfspeed_*_Datasheet.pdf), E_on + E_off vs I at 600 and 800 V (Figs. 11/12,
   PDF vector paths) -> switching-voltage exponent K_V; R_DS(on) max/typ at 25 C from their tables; closed-form loss
   averages of component_models.Inverter checked by brute-force integration over one fundamental period, plus a
   dead-time estimate (ASSUMED 0.5 us, body-diode drop 4 V).
Not done: motor (two maps already bound it; no other family map in refs).

Run: .venv/bin/python calc/phase2/component_remodel/family_priors.py -> results/phase2/component_remodel/family_priors.json
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import base64
import io
import math
import os
import re

import numpy as np
from scipy.optimize import brentq, curve_fit, least_squares

import fluids as F
import component_models as CM

ROOT = projpaths.ROOT
DS = os.path.join(ROOT, "refs", "datasheets")
OUT = os.path.join(ROOT, "results", "phase2", "component_remodel", "family_priors.json")
LPM = 1 / 60e3


# ------------------------------------------------------------------------------------------------------- A. viscosity
def walther_fit(pts):
    """Least-squares ASTM D341 line through [(T_C, nu_cSt), ...]; returns nu(T)."""
    x = np.array([math.log10(T + 273.15) for T, _ in pts])
    y = np.array([math.log10(math.log10(n + 0.7)) for _, n in pts])
    B, A = np.polyfit(x, y, 1)
    return lambda T: 10 ** (10 ** (A + B * math.log10(T + 273.15))) - 0.7


AMPCOOL = {"AC-110": (41.10, 8.11, 2.22), "AC-120": (109.4, 16.00, 3.60), "AC-122": (18.99, 5.02, 1.70),
           "AC-130": (288.0, 36.10, 6.80), "AC-140": (794.61, 67.00, 9.53)}
AMPCOOL_K = {"AC-110": (0.1382, 0.1359, 0.1325), "AC-120": (0.1478, 0.1459, 0.1430), "AC-122": (0.1383, 0.1359, 0.1325),
             "AC-130": (0.1518, 0.1508, 0.1495), "AC-140": (0.1600, 0.1584, 0.1561)}
AMPCOOL_CP = {"AC-110": (2060.8, 2212.1, 2439.0), "AC-120": (2057.5, 2206.0, 2428.8), "AC-130": (2050.2, 2203.0, 2418.0),
              "AC-140": (2046.0, 2191.2, 2409.0)}            # AC-122 printed in J/kgK and identical to AC-110: left out
PAO = {"SpectraSyn 6 (ExxonMobil sheet)": (31.0, 5.8, 7800.0), "SpectraSyn 2 (ExxonMobil PDS 07/2019)": (5.0, 1.7, 252.0),
       "SpectraSyn 4 (ExxonMobil PDS 07/2019)": (19.0, 4.1, 2900.0)}   # D95: PDS typical values, ASTM D445 (read on the web
#   12-03; the PDF refuses scripted download, browser copy requested in request.md)
AC110_70C = {"Kemerli & Moreno 2025 Table 1 (0.0034 Pa s / 783 kg/m3)": 0.0034 / 783 * 1e6}   # cSt at the 70 C inlet


def part_a():
    out = dict(ampcool_0C={}, pao_m40C={}, linearity={})
    for g, (n0, n40, n100) in AMPCOOL.items():
        p = walther_fit([(40, n40), (100, n100)])(0)
        out["ampcool_0C"][g] = dict(data=n0, pred=p, err=p / n0 - 1)
    for g, (n40, n100, nm40) in PAO.items():
        p = walther_fit([(40, n40), (100, n100)])(-40)
        out["pao_m40C"][g] = dict(data=nm40, pred=p, err=p / nm40 - 1)
    for g, ks in AMPCOOL_K.items():                          # middle point vs straight line through 0 and 100 C
        out["linearity"][g] = dict(k_mid_dev=ks[1] / (ks[0] + 0.4 * (ks[2] - ks[0])) - 1,
                                   cp_mid_dev=(AMPCOOL_CP[g][1] / (AMPCOOL_CP[g][0] + 0.4 * (AMPCOOL_CP[g][2] - AMPCOOL_CP[g][0])) - 1)
                                   if g in AMPCOOL_CP else None)
    n0, n40, n100 = AMPCOOL["AC-110"]
    p70 = walther_fit([(40, n40), (100, n100)])(70)
    out["ac110_70C"] = {k: dict(data=v, pred=p70, err=p70 / v - 1) for k, v in AC110_70C.items()}
    fits = {"40/100 (current fluids.py)": [(40, n40), (100, n100)], "0/40": [(0, n0), (40, n40)],
            "0/40/100 least squares": [(0, n0), (40, n40), (100, n100)]}
    out["ac110_cold"] = {k: {f"{T}C": walther_fit(v)(T) for T in (-30, -20, -10, 0)} for k, v in fits.items()}
    e0 = [abs(v["err"]) for v in out["ampcool_0C"].values()]
    out["summary"] = dict(ampcool_0C_err_range=[min(v["err"] for v in out["ampcool_0C"].values()),
                                                max(v["err"] for v in out["ampcool_0C"].values())],
                          ampcool_0C_mean_abs=float(np.mean(e0)))
    print("A. VISCOSITY  Walther 40/100 C -> 0 C on the AmpCool family:")
    for g, v in out["ampcool_0C"].items():
        print(f"   {g}: data {v['data']:7.2f} pred {v['pred']:7.2f} cSt  {v['err']*100:+5.1f} %")
    for g, v in out["pao_m40C"].items():
        print(f"   {g}: -40 C data {v['data']:6.0f} pred {v['pred']:6.0f} cSt {v['err']*100:+5.1f} %")
    for g, v in out["ac110_70C"].items():
        print(f"   AC-110 at 70 C, {g}: data {v['data']:.2f} pred {v['pred']:.2f} cSt {v['err']*100:+5.1f} %")
    for k, v in out["ac110_cold"].items():
        print(f"   AC-110 fit {k:26s} " + "  ".join(f"{T} {x:6.1f}" for T, x in v.items()))
    print("   k, c_p middle-point deviation from linear 0-100 C: k " +
          ", ".join(f"{v['k_mid_dev']*100:+.2f}" for v in out["linearity"].values()) + " %; c_p " +
          ", ".join(f"{v['cp_mid_dev']*100:+.2f}" for v in out["linearity"].values() if v["cp_mid_dev"] is not None) + " %")
    return out


# ---------------------------------------------------------------------------------------------- B. gerotor pump family
SCH_PDF = os.path.join(ROOT, "refs", "Schumacher_2024_ApplSci_gerotor-eop-cold-start.pdf")
SCH_T = (30.0, 60.0, 90.0, 110.0)
SCH_N = np.array([1000, 2000, 3000, 4000, 5000.0])
SCH_D = 1.4e-3 / 1000                                        # m3/rev  (1.4 L/min per 1000 rpm, Table A1)
SCH_DP = 5e5


def schumacher_fig7():
    """Measured (blue) polylines of Fig. 7 (page 9) from the PDF vector paths.  Axes from the tick labels of the first
    panel of each row (flow 0-7 L/min, efficiency 0.1-0.6); the panels share their y axis (no ticks on the others)."""
    import pdfplumber
    pg = pdfplumber.open(SCH_PDF).pages[8]
    blue = (0.1215686275, 0.4666666667, 0.7058823529)
    ticks = sorted((l["top"], l["x0"]) for l in pg.lines if l["x0"] < 102 and abs(l["top"] - l["bottom"]) < 0.1
                   and 101.5 < l["x0"] < 102.0)
    lines = [c for c in pg.curves if c.get("stroking_color") == blue and len(c["pts"]) == 5 and c["top"] < 330]
    lines.sort(key=lambda c: (c["top"] > 200, c["x0"]))
    yq = [t for t, _ in ticks if t < 200]                    # flow ticks 7 ... 0 (top to bottom)
    ye = [t for t, _ in ticks if 200 < t < 330]              # efficiency ticks 0.6 ... 0.1
    q = lambda y: (yq[-1] - y) / ((yq[-1] - yq[0]) / 7.0)
    e = lambda y: 0.6 - (y - ye[0]) / ((ye[-1] - ye[0]) / 0.5)
    Q = [[q(y) for _, y in c["pts"]] for c in lines[:4]]
    eta = [[e(y) for _, y in c["pts"]] for c in lines[4:8]]
    return np.array(Q), np.array(eta)


def lube_oil(nu100=10.0):
    nu = walther_fit([(-30, 5000.0), (100, nu100)])
    return lambda T: nu(T) * 1e-6 * 860.0 / (1 + 7e-4 * (T - 15))      # Pa s, rho 860 at 15 C ASSUMED


EMP = {"OP40": (3.14, 5000, 15.0), "OP80": (7.67, 5000, 30.0), "OP3530 scavenge": (3.88, 4000, 14.8),
       "OP3530 feeder": (3.34, 4000, 12.5)}                    # cm3/rev, max rpm, max flow L/min (pressure not stated)

# loop operating points of the Concentric 200 (component_models.main): label, L/min, Pa, fluid T
POINTS = [("normal", 10, 51.3e3, 40), ("turbo", 20, 133.1e3, 40), ("cold", 6.2, 143.5e3, -20), ("spec_AC110_40C", 10, 2e5, 40)]


def part_b():
    Q, eta = schumacher_fig7()
    slip = SCH_D * SCH_N / 60 / LPM - Q                            # L/min, per temperature x speed
    out = dict(fig7=dict(T=SCH_T, n=SCH_N.tolist(), Q_lpm=Q.tolist(), eta_t=eta.tolist()), slip_lpm=slip.tolist())
    s_mean = slip.mean(1)
    out["slip_speed_cv"] = (slip.std(1) / s_mean).tolist()
    expo = {}
    for nu100 in (8.0, 10.0, 12.0):
        mu = lube_oil(nu100)
        m = np.array([mu(T) for T in SCH_T])
        a, c = np.polyfit(np.log(m), np.log(s_mean), 1)
        expo[nu100] = dict(a=-a, mu=m.tolist(), fit_rms=float(np.std(np.log(s_mean) - (a * np.log(m) + c))))
    out["slip_exponent"] = expo
    a = expo[10.0]["a"]
    mu = lube_oil(10.0)
    # Wilson torque: T_shaft = Q dp / (eta_t omega); loss = T_shaft - D_rad dp = c_v mu omega + c_0
    D_rad = SCH_D / (2 * math.pi)
    rows = []
    for i, T in enumerate(SCH_T):
        for j, n in enumerate(SCH_N):
            w = n * 2 * math.pi / 60
            Tsh = Q[i, j] * LPM * SCH_DP / (eta[i, j] * w)
            rows.append((mu(T) * w, Tsh - D_rad * SCH_DP, T, n))
    X = np.array([[r[0], 1.0] for r in rows])
    y = np.array([r[1] for r in rows])
    k = np.array([not (r[3] == 1000 and r[2] >= 90) for r in rows])   # 1000 rpm hot: eta_t < 0.3 is slip, Q tiny
    (cv, c0), *_ = np.linalg.lstsq(X[k], y[k], rcond=None)
    out["torque"] = dict(c_v=cv, c_0=c0, C_v=cv / D_rad, C_0_over_Drad_dp=c0 / (D_rad * SCH_DP),
                         rms_rel=float(np.sqrt(np.mean(((X[k] @ [cv, c0]) - y[k]) ** 2)) / np.mean(y[k])),
                         loss_share_mean=float(np.mean(y[k] / (y[k] + D_rad * SCH_DP))))
    out["emp_eta_v_at_max"] = {kk: q / (d * 1e-3 * n) for kk, (d, n, q) in EMP.items()}

    # --- transfer to the Concentric 200: Schumacher same-gap slip against the slip of the datasheet-chart fit (D111)
    cp = CM.concentric200()
    mu_spec, D = cp.mu_ref, cp.D
    Qs_spec = cp.slip(2e5, mu_spec)                           # m3/s at 2 bar in the chart oil (Spirax S6 at 95 C)
    # same absolute gaps (b/l ~ const) -> slip independent of size: Schumacher slip scaled to 2 bar and the chart oil
    Qs_fam = s_mean[0] * LPM * (2e5 / SCH_DP) * (mu(30.0) / mu_spec) ** a
    out["concentric_spec"] = dict(chart_slip_2bar_lpm=Qs_spec / LPM, family_same_gap_slip_2bar_lpm=Qs_fam / LPM,
                                  D_chart_cm3=D * 1e6, mu_chart_oil=mu_spec, mu_30C_schumacher=mu(30.0))
    pts = {}
    for lab, V, dp, T in POINTS:
        m_ = F.props("AC-110", T)["mu"]
        r = {}
        for name, aa, Qs0 in (("model a=1", 1.0, Qs_spec), (f"family a={a:.2f}", a, Qs_spec), ("family a, same-gap slip", a, Qs_fam)):
            Qs = Qs0 * (dp / 2e5) * (mu_spec / m_) ** aa
            Dd = D
            n = (V * LPM + Qs) / Dd * 60
            r[name] = dict(n=n, eta_v=V * LPM / (V * LPM + Qs), over_3500=bool(n > 3500))
        pts[lab] = r
    out["concentric_points"] = pts
    # hydro-mechanical efficiency at the loop points from the Wilson torque, two bounds for c_0 (pressure friction vs constant)
    hm = {}
    for lab, V, dp, T in POINTS:
        m_ = F.props("AC-110", T)["mu"]
        n = pts[lab][f"family a={a:.2f}"]["n"]
        w = n * 2 * math.pi / 60
        Dr = D / (2 * math.pi)
        Tv = out["torque"]["C_v"] * m_ * w * Dr
        b1 = Tv + out["torque"]["C_0_over_Drad_dp"] * Dr * dp            # c_0 all Coulomb-pressure friction
        b2 = Tv + c0 * (D / SCH_D)                                        # c_0 constant, scaled by displacement
        hm[lab] = dict(eta_hm_pressure_friction=Dr * dp / (Dr * dp + b1), eta_hm_constant_loss=Dr * dp / (Dr * dp + b2))
    out["concentric_eta_hm"] = hm
    print(f"B. GEROTOR  Schumacher slip [L/min] at 30/60/90/110 C: {np.round(s_mean, 3).tolist()} (speed CV "
          f"{np.round(out['slip_speed_cv'], 2).tolist()}); slip ~ mu^-a: a = " +
          ", ".join(f"{v['a']:.2f} (nu100 {k:.0f})" for k, v in expo.items()))
    print(f"   Wilson torque: C_v {out['torque']['C_v']:.3e}, C_0/(D dp) {out['torque']['C_0_over_Drad_dp']:.3f}, rms "
          f"{out['torque']['rms_rel']*100:.1f} %, loss share {out['torque']['loss_share_mean']:.2f}")
    print("   EMP eta_v at max flow: " + ", ".join(f"{k} {v:.2f}" for k, v in out["emp_eta_v_at_max"].items()))
    cs = out["concentric_spec"]
    print(f"   Concentric slip at 2 bar: chart fit {cs['chart_slip_2bar_lpm']:.2f} L/min vs same-gap family {cs['family_same_gap_slip_2bar_lpm']:.2f} L/min")
    for lab, r in pts.items():
        print(f"   {lab:15s} " + " | ".join(f"{k}: n {v['n']:5.0f} eta_v {v['eta_v']:.2f}" for k, v in r.items())
              + f" | eta_hm {hm[lab]['eta_hm_pressure_friction']:.2f}-{hm[lab]['eta_hm_constant_loss']:.2f}")
    return out


# ------------------------------------------------------------------------------------------ C. centrifugal in AC-110
def part_c():
    ep = CM.ep80()
    Qb = ep.Q_bep                                             # L/min at full speed
    H = ep.dp(Qb) / (820 * 9.81)
    out = {}
    for T in (25, 40, 60):
        nu = F.ac110(T)["nu"] * 1e6
        out[f"{T}C"] = {f"{N}rpm": hi_967(nu, Qb * 0.06, H, N) for N in (4000, 5900)}
    out["family_wire_to_water"] = {"Pierburg CWA400 (212 W hyd / 444 W el)": 212 / 444,
                                   "Concentric 600 W eWP (100 L/min x 240 kPa / 600 W, if 600 W is input)": 100 * LPM * 240e3 / 600}
    print("C. CENTRIFUGAL eP80 in AC-110 (HI 9.6.7):  " + "; ".join(
        f"{T}: " + ", ".join(f"{N} B {v['B']:.2f} C_H {v['C_H']:.3f} C_eta {v['C_eta']:.3f}" for N, v in r.items())
        for T, r in out.items() if T.endswith("C")))
    return out


# --------------------------------------------------------------------------------------------- D. radiator family
# radiator family model: moved to component_models.py on 12-02 (P4 adopted, D92); aliases keep this script unchanged
from component_models import (HYDAC, AIR, X0, KX, Y0, KY, hydac_curves, eps_cross, RHO_T, CP_T, K_T, RHOA, CPA,  # noqa: E402
                              P01, fit_radiator, oil_factor, hi_967)


def part_d():
    import phase2_loop as P2
    cur, ends = hydac_curves()
    out = dict(digitised={s: {str(k): v for k, v in sorted(c.items())} for s, c in cur.items()}, curve_ends=ends, fits={})
    for phi in (0.6, 0.8, 1.0):
        f = fit_radiator(cur, phi)
        s = "OK-ELD 4.5"
        Cair = phi * AIR[s] / 3600 * RHOA * CPA
        pts = {}
        for V in (8.0, 10.0):
            for nu_t, law in ((30e-6, "turb"), (20e-6, "turb"), (30e-6, "lam")):
                for T in (65.0,):
                    p = F.ac110(T)
                    fac = oil_factor(T, f["m"], nu_t, law)
                    ua_t, ua_a = f["ua"](s, V), f["ua"](s, V, fac)
                    rc = p["rho"] * p["cp"]
                    Coil = rc * V * LPM
                    e = P01(ua_a, V, Cair, rc) / Coil
                    Ct = RHO_T * CP_T * V * LPM
                    p01t = P01(ua_t, V, Cair)
                    pts[f"{V:.0f}lpm_{law}" + (f"_nut{nu_t*1e6:.0f}" if law == "turb" else "")] = dict(UA_test=ua_t, UA_AC110=ua_a, oil_factor=fac,
                                                               kW_test_40K=p01t * 40 / 1e3, UA_eff_test=-Ct * math.log(1 - p01t / Ct),
                                                               UA_eff_loop_basis=-Coil * math.log(1 - e),
                                                               UA_loop_model=P2.ua_rad(V), oil_share_of_R=(1 / (fac * math.exp(f["p"][1 + 2 * f["sizes"].index(s)]) * V ** f["m"])) * ua_a)
        out["fits"][f"phi{phi}"] = dict(m=f["m"], rms=f["rms"], max=f["max"], Bair=f["Bair"], ok_eld_45=pts)
    f8 = out["fits"]["phi0.8"]
    print(f"D. RADIATOR  {sum(len(c) for c in cur.values())} points on {len(cur)} sizes; m = " +
          ", ".join(f"{v['m']:.2f} (phi {k[3:]}, rms {v['rms']*100:.1f} %)" for k, v in out["fits"].items()))
    for k, v in f8["ok_eld_45"].items():
        print(f"   OK-ELD 4.5 {k:12s} test oil {v['kW_test_40K']:5.2f} kW, Cr=0 UA {v['UA_eff_test']:4.0f} | UA test {v['UA_test']:5.0f}  AC-110 {v['UA_AC110']:5.0f} (oil x{v['oil_factor']:.2f}, oil share "
              f"{v['oil_share_of_R']:.2f})  loop-basis UA_eff {v['UA_eff_loop_basis']:5.0f} vs loop model {v['UA_loop_model']:5.0f} W/K")
    return out


# ------------------------------------------------------------------------------------------------ E. chiller refrigerant h
def psat_r1234yf(T):
    T1, T2, p1, p2 = 273.15, 283.15, 316e3, 439e3
    b = math.log(p2 / p1) / (1 / T1 - 1 / T2)
    return p1 * math.exp(b * (1 / T1 - 1 / (T + 273.15)))


def cooper(q, T_evap):
    pr = psat_r1234yf(T_evap) / 3382e3
    return 55 * pr ** 0.12 * (-math.log10(pr)) ** -0.55 * 114.04 ** -0.5 * q ** 0.67


def part_e():
    ch = CM.Chiller()
    h0 = CM.Chiller.H_REF
    out = {}
    for lab, (Ti, V, Te) in {"full_10lpm_50C_Te5": (50.0, 10.0, 5.0), "full_10lpm_50C_Te0": (50.0, 10.0, 0.0),
                             "sizing_6lpm_50.4C_Te5": (50.4, 6.0, 5.0)}.items():
        base = ch.run("AC-110", Ti, V, Te)
        A = 2 * max(1, (ch.N - 1) // 2) * ch.L * ch.W * ch.ENL
        h = h0
        for _ in range(30):                                   # q depends on h: iterate
            CM.Chiller.H_REF = h
            q = ch.run("AC-110", Ti, V, Te)["Q"] / A
            h = cooper(q, Te)
        cap = {}
        for hh in (2000.0, 3000.0, h, 5000.0, h * 0.7):
            CM.Chiller.H_REF = hh
            cap[f"{hh:.0f}"] = ch.run("AC-110", Ti, V, Te)["Q"] / base["Q"]
        CM.Chiller.H_REF = h0
        out[lab] = dict(Q_default=base["Q"], q_flux=q, h_cooper=h, cap_ratio=cap)
        print(f"E. CHILLER {lab}: q'' {q/1e3:.1f} kW/m2, Cooper h {h:.0f} W/m2K (default {h0:.0f}); capacity ratio vs default "
              + ", ".join(f"h {k}: {v:.3f}" for k, v in cap.items()))
    return out


# ------------------------------------------------------------------------------------------------- F. battery family
CELLS = {"BYD-Blade-2-0": 140.88, "BYD-Blade-C102F": 140.0, "LG-E63B": 61.1, "Tesla-4680": 22.5}


def batemo(name):
    t = open(os.path.join(DS, f"Batemo_CellExplorer_{name}.html"), errors="ignore").read()
    out = {}
    for key in ("energie", "laufzeit"):
        i = t.find(f"cell-{key}-m-kreis")
        seg = t[t.rfind("<svg", 0, i):t.find("</svg>", i)]
        tk = re.findall(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>([^<]+)</text>', seg)
        val = lambda s: float(s.replace("k", "")) * (1e3 if s.endswith("k") else 1)
        xs = [(float(x), val(s)) for x, y, s in tk if float(y) > 380]
        ys = [(float(y) - 4, val(s)) for x, y, s in tk if float(y) <= 380]
        kx = (xs[-1][0] - xs[0][0]) / (xs[-1][1] - xs[0][1])
        pts = re.findall(rf'href="#cell-{key}-m-kreis" style="--mx:([\d.]+);--my:([\d.]+)', t)
        P = [(float(x) - xs[0][0]) / kx + xs[0][1] for x, _ in pts]
        if key == "laufzeit":
            ky = (ys[0][0] - ys[-1][0]) / (math.log10(ys[-1][1]) - math.log10(ys[0][1]))
            v = [10 ** (math.log10(ys[0][1]) + (ys[0][0] - float(y)) / ky) for _, y in pts]
        else:
            ky = (ys[0][0] - ys[-1][0]) / (ys[-1][1] - ys[0][1])
            v = [ys[0][1] + (ys[0][0] - float(y)) / ky for _, y in pts]
        out[key] = (np.array(P), np.array(v))
    return dict(P=out["energie"][0], E_Wh=out["energie"][1], t_s=out["laufzeit"][1])


HEAT = lambda I, R, b, I0: R * I * I + b * I * np.arcsinh(I / I0)


def heat_points(d, Q_ah, knee=2.5, floor=0.85):
    """Energy-balance heat as component_models.fit_cell_heat, with the run set chosen the same way for every cell:
    reference = the lowest non-zero power run (C/10-class, 45 W for the Blades); heat points = the runs on the
    energy plateau, i.e. before the first interval whose energy loss per W exceeds 2.5 x the median of the first four
    (the 'knee' where runs start to end on the voltage/temperature limit), and delivering >= 85 % of the reference
    energy.  For the Blade 2.0 this reproduces the 7 points of fit_cell_heat (P <= 1.7 kW)."""
    o = np.argsort(d["P"])
    P, E, t = d["P"][o], d["E_Wh"][o], d["t_s"][o]
    r = int(np.argmax(P > 1.0))
    s = (E[r:-1] - E[r + 1:]) / (P[r + 1:] - P[r:-1])
    base = np.median(s[:4])
    kn = next((i for i, v in enumerate(s) if v > knee * base), len(s))
    k = np.arange(r + 1, r + 1 + kn)
    k = k[E[k] >= floor * E[r]]
    I = Q_ah * 3600 / t[k]
    q = (E[r] - E[k]) * 3600 / t[k]
    return I, q


def part_f():
    out = {}
    for name, Qah in CELLS.items():
        d = batemo(name)
        I, q = heat_points(d, Qah)
        r = dict(n=len(I), I_max=float(I.max()), C_max=float(I.max() / Qah))
        try:
            p, _ = curve_fit(HEAT, I, q, p0=[3e-4 * 140 / Qah, 0.05, 50 * Qah / 140], sigma=np.maximum(0.05 * q, 0.2), maxfev=40000,
                             bounds=([0, 0, 0.1], [1, 1, 1e4]))
            r["fit_all_max_err"] = float(np.max(np.abs(HEAT(I, *p) / q - 1)))
            k = I <= I.min() + 0.75 * (I.max() - I.min())
            if (~k).sum() >= 1 and k.sum() >= 4:
                p2, _ = curve_fit(HEAT, I[k], q[k], p0=p, sigma=np.maximum(0.05 * q[k], 0.2), maxfev=40000, bounds=([0, 0, 0.1], [1, 1, 1e4]))
                r["holdout"] = dict(I_fit_max=float(I[k].max()), I_test=I[~k].tolist(), ratio=(I[~k] / I[k].max()).tolist(),
                                    err=(HEAT(I[~k], *p2) / q[~k] - 1).tolist())
                for lab, f in (("I^2 R only", lambda I, R: R * I * I), ("u I + R I^2", lambda I, u, R: u * I + R * I * I)):
                    pp, _ = curve_fit(f, I[k], q[k], sigma=np.maximum(0.05 * q[k], 0.2), maxfev=20000)
                    r["holdout"][lab] = (f(I[~k], *pp) / q[~k] - 1).tolist()
        except RuntimeError as e:
            r["error"] = str(e)
        r.update(I=I.tolist(), q=q.tolist())
        out[name] = r
        h = r.get("holdout", {})
        print(f"F. CELL {name:16s} {r['n']} heat points to {r['I_max']:.0f} A ({r['C_max']:.1f} C); asinh fit max {r.get('fit_all_max_err', float('nan'))*100:4.1f} %"
              + (f"; hold-out x{max(h['ratio']):.2f}: asinh {np.round(np.array(h['err'])*100, 1).tolist()} %, "
                 f"I2R {np.round(np.array(h['I^2 R only'])*100, 1).tolist()} %, uI+RI2 {np.round(np.array(h['u I + R I^2'])*100, 1).tolist()} %" if h else ""))
    return out


# ------------------------------------------------------------------------------------------------ G. inverter losses
WOLF = ["CAB400M12XM3", "EAB450M12XM3", "CAB525F12XM3", "CAB760M12HM3"]
# R_DS(on) at 25 C, typ / max [mOhm] (datasheet tables; maximum published at 25 C only, as for the Infineon module)
WOLF_RDS = {"CAB400M12XM3": (4.0, 5.2), "EAB450M12XM3": (2.6, 3.7), "CAB525F12XM3": (2.6, 3.4), "CAB760M12HM3": (1.33, 1.73)}


def wolfspeed_kv(name):
    """E_on + E_off vs I_DS at 600 V (Fig. 11) and 800 V (Fig. 12), 25 C, from the PDF vector paths (page 5); the
    topmost curve of each chart is E_on + E_off.  Axes from the tick-label words.  Returns K_V(I) = ln(E800/E600)/ln(4/3)."""
    import pdfplumber
    pg = pdfplumber.open(os.path.join(DS, f"Wolfspeed_{name}_Datasheet.pdf")).pages[4]
    W, H = pg.width, pg.height
    words = pg.extract_words()
    out = {}
    for half, (x0, x1) in (("600", (0, W / 2)), ("800", (W / 2, W))):
        cs = sorted([c for c in pg.curves if x0 <= c["x0"] < x1 and c["top"] > H * 0.62], key=lambda c: c["top"])
        tot = cs[0]
        nums = [w for w in words if x0 <= w["x0"] < x1 and H * 0.62 < w["top"] < H * 0.9 and re.fullmatch(r"\d+", w["text"])]
        xs = sorted({round(w["top"]) for w in nums}, key=lambda t: -sum(1 for w in nums if round(w["top"]) == t))[0]
        xt = [((w["x0"] + w["x1"]) / 2, float(w["text"])) for w in nums if round(w["top"]) == xs]
        yt = [((w["top"] + w["bottom"]) / 2, float(w["text"])) for w in nums if w["x1"] < min(x for x, _ in xt) - 2]
        ax = np.polyfit([p for p, _ in xt], [v for _, v in xt], 1)
        ay = np.polyfit([p for p, _ in yt], [v for _, v in yt], 1)
        I = np.polyval(ax, [x for x, _ in tot["pts"]])
        E = np.polyval(ay, [y for _, y in tot["pts"]])
        out[half] = (I, E)
    Ig = np.arange(200, 801, 100.0)
    Ig = Ig[(Ig >= max(out["600"][0].min(), out["800"][0].min())) & (Ig <= min(out["600"][0].max(), out["800"][0].max()))]
    e6 = np.interp(Ig, *out["600"])
    e8 = np.interp(Ig, *out["800"])
    return dict(I=Ig.tolist(), E600=e6.tolist(), E800=e8.tolist(), KV=(np.log(e8 / e6) / math.log(800 / 600)).tolist())


def pwm_numeric(inv, P_ac, V_dc=650.0, Tj=None, t_dead=0.0, V_sd=4.0, n=20000):
    """Per-switch losses by brute force over one fundamental period (sine PWM, sync rectification, one hard
    switching event pair per carrier period at |i|) with the model's own device data -> checks the closed-form
    averages of Inverter.losses (R_DS(on) taken at I_pk/2, a I/pi + b I^2/4).  Dead time: body diode V_sd for t_dead
    twice per carrier period (ASSUMED V_sd 4 V at V_GS -5 V, typical of 1200 V SiC 3rd-quadrant curves)."""
    L = inv.losses(P_ac, V_dc, Tj)
    Ipk, phi = L["I_pk"], math.acos(inv.pf)
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    i = Ipk * np.sin(th - phi)
    d = (1 + inv.m * np.sin(th)) / 2
    R = np.array([inv.rds(Tj, abs(x)) for x in i])
    cond = float(np.mean(R * i * i * d))
    kv = (V_dc / inv.V_REF) ** inv.KV
    Esw = (inv.ea * np.abs(i) + inv.eb * i * i) * kv
    sw = float(inv.f_sw * np.mean(Esw) / 2)
    dead = float(inv.f_sw * 2 * t_dead * V_sd * np.mean(np.abs(i)) / 2)
    return dict(analytic_cond=L["cond"], numeric_cond=cond, analytic_sw=L["sw"], numeric_sw=sw, dead_time=dead,
                per_switch_analytic=L["per_switch"])


def part_g():
    out = dict(kv={}, rds_max_typ={k: v[1] / v[0] for k, v in WOLF_RDS.items()}, infineon_rds_max_typ=3.70 / 2.75)
    for w in WOLF:
        out["kv"][w] = wolfspeed_kv(w)
    allk = [k for v in out["kv"].values() for k in v["KV"]]
    out["kv_range"] = [min(allk), max(allk)]
    inv = CM.Inverter()
    imp = {}
    for P in (55e3, 100e3, 150e3):
        r = {}
        for lab, k in (("model 1.3", 1.3), ("family min", min(allk)), ("family max", max(allk))):
            inv.KV = k
            o = inv.operate(P, 65.0)
            r[lab] = dict(KV=k, Q=o["Q"], Tj=o["Tj"], sw=o["sw"])
        inv.KV = 1.3
        imp[f"{P/1e3:.0f}kW"] = r
    out["impact_650V"] = imp
    for kv8 in (1.3, max(allk)):                              # what the exponent would mean at an 800 V bus
        inv.KV = kv8
        out[f"sw_ratio_800V_KV{kv8:.2f}"] = (800 / 600) ** kv8
    inv.KV = 1.3
    num = {}
    for P in (55e3, 100e3, 150e3):
        Tj = inv.operate(P, 65.0)["Tj"]
        num[f"{P/1e3:.0f}kW"] = dict(pwm_numeric(inv, P, 650.0, Tj, t_dead=0.5e-6), Tj=Tj)
    out["averaging_check"] = num
    print("G. INVERTER  Wolfspeed E_on+E_off 600 -> 800 V exponent K_V: " + "; ".join(
        f"{w} " + ",".join(f"{k:.2f}" for k in v["KV"]) for w, v in out["kv"].items()))
    print("   R_DS(on) max/typ at 25 C: " + ", ".join(f"{k} {v:.2f}" for k, v in out["rds_max_typ"].items())
          + f"; Infineon {out['infineon_rds_max_typ']:.3f}")
    for k, r in imp.items():
        print(f"   {k}: " + " | ".join(f"{lab} (K_V {v['KV']:.2f}): Q {v['Q']:.0f} W, T_j {v['Tj']:.1f} C" for lab, v in r.items()))
    for k, v in num.items():
        print(f"   averaging {k}: cond {v['analytic_cond']:.1f} vs {v['numeric_cond']:.1f} W, sw {v['analytic_sw']:.1f} vs "
              f"{v['numeric_sw']:.1f} W per switch; dead time 0.5 us {v['dead_time']:.2f} W")
    return out


def loop_check(d):
    """The D79 loop (loop_model.best) with the old radiator basis of D52/D66, 300 (V/10)^0.565 W/K ("default" = old), against
    the family LOWER bound (laminar oil side, lowest of the three air-flow fractions), which is the model default since D92."""
    import loop_model as L
    import phase2_loop as P2
    lam = {k: v["ok_eld_45"] for k, v in d["fits"].items()}
    ua10 = min(v["10lpm_lam"]["UA_eff_loop_basis"] for v in lam.values())
    ua8 = min(v["8lpm_lam"]["UA_eff_loop_basis"] for v in lam.values())
    n = math.log(ua10 / ua8) / math.log(10 / 8)
    orig, out = CM.radiator_ua, dict(ua10=ua10, n=n)
    for lab, fn in (("default", P2.ua_rad), ("family_lower_bound", lambda v, ua=ua10: ua * (v / 10.0) ** n)):
        CM.radiator_ua = fn
        for case in ("cont", "peak"):
            for Ta in (25.0, 40.0):
                b = L.best(case, Ta)[0]
                out[f"{lab}_{case}_{Ta:.0f}"] = {k: float(b[k]) for k in ("x", "Q_rad", "Q_ch", "W_aux", "T_mot_out")}
    CM.radiator_ua = orig
    print(f"   loop what-if, radiator {ua10:.0f} (V/10)^{n:.2f} W/K: " + "; ".join(
        f"{c} {T}: Q_ch {out['default_'+c+'_'+T]['Q_ch']/1e3:.2f} -> {out['family_lower_bound_'+c+'_'+T]['Q_ch']/1e3:.2f} kW, "
        f"W_aux {out['default_'+c+'_'+T]['W_aux']:.0f} -> {out['family_lower_bound_'+c+'_'+T]['W_aux']:.0f} W"
        for c in ("cont", "peak") for T in ("25", "40")))
    return out


def main():
    out = dict(A_viscosity=part_a(), B_gerotor=part_b(), C_centrifugal=part_c(), D_radiator=part_d(),
               E_chiller=part_e(), F_battery=part_f(), G_inverter=part_g())
    out["D_radiator"]["loop_check"] = loop_check(out["D_radiator"])
    projpaths.dump(out, OUT)
    print(f"-> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
