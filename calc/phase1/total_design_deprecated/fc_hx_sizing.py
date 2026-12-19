"""Fast-charge HX sizing (AC-110 / station coolant, brazed plate) for the two V2 options, and the HX-mass vs coil-power
penalty on the vehicle (D71 draft, 2026-11-29).

Question (user 11-29): V2 normally open (2 x 13.0 kPa at 120 L/min, HX allowance 111.1 kPa, coils powered while driving)
or normally closed (2 x 22.7 kPa, allowance 91.7 kPa, no power while driving)? Which costs more: the larger HX or the coil power?

HX model: counterflow chevron brazed-plate HX, Martin (1996) correlation as in the VDI Heat Atlas (2010) chapter B6 / N6:
  1/sqrt(xi) = cos(phi) / sqrt(0.18 tan(phi) + 0.36 sin(phi) + xi0/cos(phi)) + (1 - cos(phi)) / sqrt(3.8 xi1)
  xi0 = 64/Re (Re < 2000) else (1.8 log10 Re - 1.5)^-2;  xi1 = 597/Re + 3.85 (Re < 2000) else 39/Re^0.289
  Nu = 0.122 Pr^(1/3) (mu/mu_w)^(1/6) (xi Re^2 sin 2phi)^0.374;  dp_channel = xi (L/d_h) rho u^2 / 2
  d_h = 2 b / Phi, Re = rho u d_h / mu, u = V / (n_channels W b);  ports 1.5 velocity heads (Shah & Focke 1988 order).
Duty (cooling_notes.typ, D67): 61 kW peak at end of charge, AC-110 120 L/min, battery inlet (= HX AC-110 outlet) 30 C
  (the 4.8 C CFD basis); AC-110 properties from calc/fluids.py.
Correlation checked against the paper (refs/Martin_1996_CEP_chevron-plate-HX.pdf, Eqs. 6-10, 18 with the standard set
  (a, b, c) = (3.8, 0.18, 0.36), and Eq. 28); d_h = 4 a_hat / Phi = 2 b / Phi; u = flow / (gaps x width x 2 a_hat).
Plate: SWEP B427 (refs/datasheets/SWEP_B427_datasheet.pdf, B427M2/D-SC-S): port centres C = 567 mm (= L_p), plate
  width B = 304 mm, plate pitch 2.29 mm (pack length F = 36.00 + 2.29 NoP mm), channel volume 0.405 dm3, mass
  30.52 + 0.59 NoP kg excl. connections, 4" connections, 316 plates + Cu braze, max particle 1 mm.
ASSUMED: station coolant WEG 50/50 at 20 C and 100 L/min (no standard charger interface, request.md B15; sensitivity
  60 / 150 L/min printed); plate thickness 0.4 mm -> gap b = 2.29 - 0.4 = 1.89 mm (check: channel volume / b = 0.214 m2
  vs plate face 0.694 x 0.304 = 0.211 m2); width between the brazed edges 0.28 m; "M" plate = mixed H/L channels ->
  phi 45 deg (sensitivity 30 / 60 deg); Phi 1.17; AISI 316 k 16 W/mK; clean surfaces (no fouling resistance).
Vehicle penalty: extra mass -> extra wheel work per km = (g C_rr + (1 - r) PKE/2) per kg; C_rr 0.010, PKE (positive
  kinetic energy, WLTC class 3) 0.35 m/s2, regen recovery r 0 / 0.6 bracket, WLTC mean speed 46.5 km/h, drivetrain
  (battery -> wheel) 0.85; coil power: 2 valves x 0.8 A x 13.5 V (Rheinmetall F0001 brochure "< 0.8 A at 20 C" for
  its small coolant valves; the 2-way ultra-high-flow coil is not published, request.md B17), DC/DC 0.90; all ASSUMED
  values marked here.  Writes results/phase1/total_design_deprecated/fc_hx_sizing.json.  Run: .venv/bin/python calc/phase1/total_design_deprecated/fc_hx_sizing.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import fluids as F
import small_parts as SP

ROOT = projpaths.ROOT
FC = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))["fastcharge_external"]["120"]

Q, V_OIL, T_OIL_OUT = 61e3, 120.0 / 60e3, 30.0
T_W_IN = 20.0
L, W, T_PL, ENL, K_PL = 0.567, 0.28, 0.4e-3, 1.17, 16.0
B = 2.29e-3 - T_PL
PHI_DEG = float(os.environ.get("PHI_DEG", 45.0))
D_PORT, M_FIX, M_PLATE = 0.1, 30.52, 0.59
DH = 2 * B / ENL
PHI = math.radians(PHI_DEG)


def martin(Re):
    xi0 = 64 / Re if Re < 2000 else (1.8 * math.log10(Re) - 1.5) ** -2
    xi1 = 597 / Re + 3.85 if Re < 2000 else 39 / Re ** 0.289
    s = math.cos(PHI) / math.sqrt(0.18 * math.tan(PHI) + 0.36 * math.sin(PHI) + xi0 / math.cos(PHI)) \
        + (1 - math.cos(PHI)) / math.sqrt(3.8 * xi1)
    return s ** -2


def side(fluid, T, Tw, vdot, n, passes=1, dp_fac=1.0):
    p, pw = F.props(fluid, T), F.props(fluid, Tw)
    u = vdot / (n * W * B)
    Re = p["rho"] * u * DH / p["mu"]
    xi = martin(Re)
    Nu = 0.122 * p["Pr"] ** (1 / 3) * (p["mu"] / pw["mu"]) ** (1 / 6) * (xi * Re ** 2 * math.sin(2 * PHI)) ** 0.374
    up = vdot / (math.pi / 4 * D_PORT ** 2)
    dp = dp_fac * (xi * (passes * L / DH) * p["rho"] * u ** 2 / 2 + 1.5 * passes * p["rho"] * up ** 2 / 2)
    return dict(h=Nu * p["k"] / DH, dp=dp, Re=Re, u=u)


def design(v_w_lpm, passes=1, dp_fac=1.0):
    po = F.props("AC-110", T_OIL_OUT + 8)
    m_o = V_OIL * po["rho"]
    T_oil_in = T_OIL_OUT + Q / (m_o * po["cp"])
    pw = F.props("WEG", T_W_IN + 5)
    V_W = v_w_lpm / 60e3
    T_w_out = T_W_IN + Q / (V_W * pw["rho"] * pw["cp"])
    d1, d2 = T_oil_in - T_w_out, T_OIL_OUT - T_W_IN
    lmtd = (d1 - d2) / math.log(d1 / d2)
    UA_req = Q / lmtd
    To, Tw = 0.5 * (T_oil_in + T_OIL_OUT), 0.5 * (T_W_IN + T_w_out)
    rows = []
    for N in range(11, 401, 2):                 # odd plate count -> equal channels per side
        n = (N - 1) // (2 * passes)             # channels per pass; same pass number on both sides (counterflow)
        if n < 2:
            continue
        Twall = 0.5 * (To + Tw)
        o, w = side("AC-110", To, Twall, V_OIL, n, passes, dp_fac), side("WEG", Tw, Twall, V_W, n, passes)
        U = 1 / (1 / o["h"] + T_PL / K_PL + 1 / w["h"])
        A = (N - 2) * ENL * L * W
        rows.append(dict(N=N, UA=U * A, dp_oil=o["dp"], dp_w=w["dp"], h_oil=o["h"], h_w=w["h"], Re_oil=o["Re"],
                         Re_w=w["Re"], mass=M_FIX + N * M_PLATE, A=A))
    out = dict(T_oil_in=T_oil_in, T_w_out=T_w_out, LMTD=lmtd, UA_req=UA_req, cases={})
    for case, allow in (("NO", FC["hx_allowance_at_200kPa"]), ("NC", FC["hx_allowance_NC"])):
        ok = [r for r in rows if r["UA"] >= UA_req and r["dp_oil"] <= allow]
        n_ua = next(r["N"] for r in rows if r["UA"] >= UA_req)
        n_dp = next(r["N"] for r in rows if r["dp_oil"] <= allow)
        best = ok[0]
        out["cases"][case] = dict(allowance=allow, N_for_UA=n_ua, N_for_dp=n_dp,
                                  binding="dp" if n_dp > n_ua else "UA", **best)
    return out


res = {"basis": dict(Q=Q, V_oil_lpm=120.0, T_oil_out=T_OIL_OUT, T_w_in=T_W_IN, M_plate=M_PLATE), "station_flow": {},
       "passes_100": {}}
for vw, ps in ((60.0, 1), (100.0, 1), (150.0, 1), (100.0, 2), (100.0, 3), (100.0, 4)):
    d = design(vw, ps)
    if ps == 1:
        res["station_flow"][str(int(vw))] = d
    else:
        res["passes_100"][str(ps)] = d
    print(f"[{ps} pass] station coolant {vw:.0f} L/min: AC-110 {d['T_oil_in']:.1f} -> {T_OIL_OUT:.0f} C, WEG {T_W_IN:.0f} -> "
          f"{d['T_w_out']:.1f} C, LMTD {d['LMTD']:.1f} K, UA req {d['UA_req']/1e3:.2f} kW/K")
    for c, r in d["cases"].items():
        print(f"   {c}: allowance {r['allowance']/1e3:5.1f} kPa -> N {r['N']} plates (UA needs {r['N_for_UA']}, dp needs "
              f"{r['N_for_dp']}; binding {r['binding']}), dp_oil {r['dp_oil']/1e3:5.1f} kPa, Re_oil {r['Re_oil']:.0f}, "
              f"h_oil {r['h_oil']:.0f}, h_w {r['h_w']:.0f} W/m2K, mass {r['mass']:.1f} kg, dp_w {r['dp_w']/1e3:.1f} kPa")

# ---- vehicle penalty: extra HX mass vs coil power (battery side, average while driving) ---------------------------
G, CRR, PKE, V_MEAN, ETA_DT = 9.81, 0.010, 0.35, 46.5 / 3.6, 0.85
I_COIL, U_12V, ETA_DCDC = 0.8, 13.5, 0.90
w_per_kg = {f"regen_{r}": (G * CRR + (1 - r) * PKE / 2) * V_MEAN / ETA_DT for r in (0.6, 0.0)}
w_per_kg["highway_100kmh_rolling"] = G * CRR * (100 / 3.6) / ETA_DT
P_coil = 2 * I_COIL * U_12V / ETA_DCDC
best = {c: min([res["station_flow"]["100"]["cases"][c]] + [res["passes_100"][k]["cases"][c] for k in res["passes_100"]],
               key=lambda r: r["mass"]) for c in ("NO", "NC")}
res["best_100"] = best
for c, r in best.items():
    print(f"lightest design at 100 L/min station coolant, {c}: N {r['N']}, {r['mass']:.1f} kg, dp_oil {r['dp_oil']/1e3:.1f} kPa")
dm = best["NC"]["mass"] - best["NO"]["mass"]
# friction uncertainty: oil-side dp +30 % (Martin correlation at Re 80-250, low end of its data)
best_hi = {c: min([design(100.0, ps, 1.3)["cases"][c] for ps in (1, 2, 3, 4)], key=lambda r: r["mass"]) for c in ("NO", "NC")}
res["best_100_dp130"] = best_hi
for c, r in best_hi.items():
    print(f"lightest design, oil dp +30 %, {c}: N {r['N']}, {r['mass']:.1f} kg, dp_oil {r['dp_oil']/1e3:.1f} kPa")
dm_hi = best_hi["NC"]["mass"] - best_hi["NO"]["mass"]
res["penalty"] = dict(W_per_kg=w_per_kg, P_coil_battery=P_coil, dm_HX=dm, dm_HX_dp130=dm_hi,
                      P_mass={k: v * dm for k, v in w_per_kg.items()},
                      breakeven_kg={k: P_coil / v for k, v in w_per_kg.items()})
print(f"\nvehicle penalty per kg carried (battery side): " + ", ".join(f"{k} {v:.2f} W/kg" for k, v in w_per_kg.items()))
print(f"NC HX heavier by {dm:.2f} kg -> {', '.join(f'{k} {v*dm:.1f} W' for k, v in w_per_kg.items())}")
print(f"NO coils powered while driving: 2 x {I_COIL} A x {U_12V} V / {ETA_DCDC} = {P_coil:.1f} W at the battery "
      f"(break-even HX mass {', '.join(f'{k} {P_coil/v:.0f} kg' for k, v in w_per_kg.items())})")
# V2 / V5 arrangements: drive-mode barriers, coil power while driving, extra mass vs the lightest arrangement.
# HX: same plate count for every arrangement here (dm_HX = 0 nominal and at +30 % dp with the B427 plate); without V5 the
# HX allowance rises by V5's dp (10.5 kPa), which only adds margin.
lo, hi = w_per_kg["regen_0.6"], w_per_kg["regen_0.0"]
opts = {"NC, no V5": dict(barriers=2, coil=(0.0, 0.0), dm=dm),
        "NO + V5": dict(barriers=1, coil=(0.0, 0.0), dm=SP.M_V5),
        "NC + V5": dict(barriers=3, coil=(0.0, 0.0), dm=dm + SP.M_V5),
        "NO held + V5": dict(barriers=3, coil=(P_coil / 3, P_coil), dm=SP.M_V5)}
for k, o in opts.items():
    o["P_W"] = (o["coil"][0] + o["dm"] * lo, o["coil"][1] + o["dm"] * hi)
    print(f"  {k:13s}: barriers {o['barriers']}, coil {o['coil'][0]:.0f}-{o['coil'][1]:.0f} W, extra mass {o['dm']:.2f} kg "
          f"-> {o['P_W'][0]:.1f}-{o['P_W'][1]:.1f} W while driving")
res["options"] = opts
json.dump(res, open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_hx_sizing.json"), "w"), indent=1)
