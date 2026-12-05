"""Equivalent models of the selected COTS components, reverse-engineered from their public data (user 12-01).

Purpose: prototyping is done; each selected part gets a small model calibrated on its datasheet so that bench or vehicle
measurements can be compared with it, and each model can be RE-FITTED to those measurements (`fit_*` functions).
Every class holds its datasheet-calibrated defaults; `check()` prints model vs source.  Run:
    .venv/bin/python calc/phase2/component_remodel/component_models.py          -> fits, checks, results/phase2/component_remodel/component_models.json
Use from other scripts:  import component_models as CM; m = CM.Motor(); m.loss(T_Nm, n_rpm)

Components and what the data allows (evidence level in brackets):
1. Motor  BorgWarner/Remy HVH250-090 (D64)  [map digitised, envelope read by eye]
   Loss model P_loss = c0 + kc T^2 + kh w + ke w^2 + kw w^3 + kL T w^2 (copper / hysteresis / eddy / windage / load-
   dependent iron loss, semi-empirical form) fitted by non-negative least squares to an efficiency map digitised by
   colour (each map pixel matched to the nearest colour-bar colour; contour lines and antialiasing rejected).  Two maps,
   two bounds (the map's bus voltage sets the field weakening, which the loss model does not separate):
     "remy": Remy HVH250-090-SOM sheet p. 2 - our exact motor, but its envelope is the sheet's ~400 V peak curve
             (max ~96 kW at 5000 rpm, 50 kW at 8000 rpm), so at speed it is voltage-limited -> LOW-efficiency bound for
             our 650 V bus (peak 94 %).  It does not cover 100 kW above ~5500 rpm or 150 kW at all: such points are
             extrapolated (`in_map` flag);
     "cons": DEFAULT (user 12-01: "conservative, but not too much"): BW loss x K, K = sqrt(median Remy/BW loss ratio over
             the speed-torque area both maps cover) = geometric midpoint of the two maps (ratio 1.75 -> K 1.32, about
             -1.7 %-pt efficiency vs BW).  The ratio is ~1.75 even at low speed, so it is not only the Remy map's lower bus
             voltage: it bounds a generation/measurement difference too.
     "bw":   BorgWarner HVH250 product sheet - "typical representative" map of the series (envelope to 420 N m, i.e. not
             the -090 envelope; voltage not stated) -> HIGH-efficiency bound (peak 95.8 %).
   Temperature: copper loss x (1 + 0.00393 (T_w - T_ref)) x (kE_ref/kE(T_rotor))^2, kE from the sheet's BEMF line
   (50 Vrms/krpm at -40 C to 36 at 160 C, read by eye); T_ref = 90 C winding and rotor ASSUMED for the map.
   Envelope: Remy (now BorgWarner) HVH250-090S series-stator sheet, 2010 (Remy_HVH250_090_115_Specs_2010.pdf p. 1): 315 N m peak,
   210 N m continuous; corner power vs DC bus read by eye and fitted P = a V (no field-weakening roll-off above the corner).
   All loss goes to the oil (as calc/phase1/total_design_deprecated/phase2_loop.py).
2. Drive pump  Concentric 200 Series e-OP (D62)  [datasheet flow chart fitted (D111) + ASSUMED efficiencies]
   Positive displacement (D93): Q = D n - K_s dp/mu_ref (mu_ref/mu)^0.66; Wilson torque from a measured gerotor (PDPump).  D and K_s
   fitted to the datasheet chart (Shell Spirax S6 at 95 C, 1000-3500 rpm, 0.6-5 bar; chart-oil viscosity ASSUMED ATF class).
3. Fast-charge pump  MAHLE eP80 (D62, Track 1 only)  [shape borrowed, magnitude from the platform envelope]
   Centrifugal, affinity form dp = a0 s^2 + a1 s Q + a2 Q^2 fitted to the Pierburg CWA400 curve (datasheet chart, read by eye,
   plus its printed points 150 L/min @ 0.85 bar, 220 @ 0.55), then scaled to the eP80 platform (max 2 bar, max 235 L/min).
   Efficiency parabola anchored at the CWA400 point (444 W electrical, 212 W hydraulic at 150 L/min -> 0.48).
   Viscosity derating by ANSI/HI 9.6.7 in AC-110 (D93).
4. Drive chiller  Valeo battery chiller (D68)  [geometry from the web page, capacity calibrated to the class rating]
   Brazed-plate evaporator, refrigerant side at constant T_evap -> eps = 1 - exp(-NTU).  Coolant side: Martin (1996)
   chevron correlation (as in calc/phase1/total_design_deprecated/fc_hx_sizing.py).  Class: 12 kW glycol rating (D81, user 12-01: one more class after the
   D80 loop left 40 C short; was 11 kW, D79).  11 kW was "one class up" (D79): the
   smallest rating whose AC-110 capacity at the old sizing point (6.0 L/min, 50.4 C in, T_evap 5 C) meets the >= 6.5 kW
   spec (9 kW: 5.57, 10 kW: 6.08, 11 kW: 6.51, 12 kW: 6.87 kW).  Plate 132.8 x 62 mm (Valeo page [W1] in cooling_notes);
   ASSUMED: flow length 0.105 m, width 0.050 m, plate 0.4 mm Al, chevron 60 deg, enlargement 1.17, refrigerant-side h
   3000 W/m2K (evaporating R-1234yf, typical BPHE range 2000-5000), port 16 mm.  Plate count N and gap calibrated so
   that the WEG rating = 12 kW (see above; 11 kW in D79, 9 kW before) and 10 kPa (middle of the team survey's 5-15 kPa) at WEG
   10 L/min, 35 C inlet, T_evap 5 C (rating condition ASSUMED; WEG properties of calc/fluids.py are constant 65 C values,
   so the WEG viscosity at 35 C is understated ~2x and the calibrated gap is on the small side).
   Compressor: COP = eta_II T_e / (T_c - T_e), T_c = T_amb + 15 K, eta_II fitted to [S13] COP 3.5 / 2.5 at 25 / 40 C.
5. Battery  BYD Blade 2.0 cell (D58)  [13 measured points, Batemo]
   Data: Batemo's 13 constant-power discharges at 25 C (usable energy, runtime, max surface temperature vs power; exact SVG
   coordinates of refs/datasheets/Batemo_CellExplorer_BYD-Blade-2-0.html; runs stop at 2.5 V or 80 C).
   Heat (what the loop needs), stage 1: energy shortfall vs the C/10 run = heat, q = R_h I^2 + b I asinh(I/I0) (ohmic +
   Butler-Volmer overpotential) on the runs that deliver ~full charge (<= 1.7 kW).  A pure I^2 R does not fit (q/I is not
   proportional to I).
   Voltage and bench thermal, stage 2 (heat fixed): OCV(SOC) - R0 - R1||C1 and a two-node (core/surface) lumped cell to
   energy, runtime and surface temperature; the temperatures are then an independent check of the stage-1 heat.
   OCV: generic LFP shape (ASSUMED, literature-typical plateau) shifted by a fitted dV; capacity 140.88 Ah and mass 2.50 kg
   measured (Batemo); c_p 1420 J/kgK (calc/phase1/total_design_deprecated/phase2_loop.py); R(T) Arrhenius, Ea 20.4 kJ/mol from the Wu 2021 -20/25 C DCIR
   ratio used in calc/phase1/total_design_deprecated/power_chain.py (not fitted: all runs start at 25 C).  hA and R_c belong to Batemo's bench, not to our
   immersion pack.  Pack: 200S1P (D58).
6. Inverter  SiC MOSFET switches of the Infineon FS03MR12A6MA1B (HybridPACK Drive) on our package E + jetc cooler
   [datasheet tables + charts read by eye]
   Per switch (= 3 of our 18 dies): conduction with synchronous rectification P = R_ds(T_j, I) I_pk^2 / 4;
   switching P = f_sw [a I_pk/pi + b I_pk^2/4] (V_dc/600)^1.3 from the E_on + E_off(I_D) chart at 150 C;
   reverse recovery E_rec 4.7 mJ at 400 A, 150 C, scaled linearly in I and V.  R_ds(T) from the table/chart, R_ds(I) slope
   from the chart.  Sinusoidal PWM: V_ph,rms = m V_dc / (2 sqrt 2), I_pk = sqrt2 P / (3 V_ph,rms cos phi).
   ASSUMED: f_sw 10 kHz, m 0.9, cos phi 0.9, voltage exponent 1.3, dead-time diode conduction neglected.
   Junction: our module CFD point (mod_jetc_q3.33_c24, T_j 152.5 C at 65 C inlet and 2000/18 W per die) with the project's
   exponents (theta ~ Q^S_Q, dTj/dTin; results/phase1/inverter_deprecated/sens_AE_fd.json), solved together with R_ds(T_j).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import base64
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fluids as F  # noqa: E402

ROOT = projpaths.ROOT
DS = os.path.join(ROOT, "refs", "datasheets")
LPM = 1 / 60e3
RPM = 2 * math.pi / 60


def J(name):
    return json.load(open(projpaths.res(f"{name}.json")))


# ----------------------------------------------------------------------------------------------------------------- motor
MAPS = {
    # Remy HVH250-090-SOM sheet p. 2 (300 dpi render, crop origin 150,300; crop saved as
    # report/phase1/motor/photos/remy_hvh250_090_map.png): 70 C inlet, 15 L/min; envelope max ~96 kW at 5000 rpm, 50 kW at
    # 8000 rpm = the sheet's ~400 V peak curve (voltage-limited above ~5000 rpm)
    "remy": dict(x0=170, n0=1000, kx=0.092857, y0=610, T0=50, ky=2.202, cb_x=887, cb=None, box=(45, 690, 128, 818)),
    # BorgWarner HVH250 product sheet map ("typical representative", report/phase1/motor/photos/hvh250_map.png, crop of p. 2);
    # tick labels: 94 % at row 106, 74 % at row 712.5 (30.3 px per %), values above 95.8 % clipped
    "bw": dict(x0=135, n0=0, kx=0.0707, y0=712.5, T0=0, ky=1.58, cb_x=960, cb=(106, 94.0, 712.5, 74.0), box=(84, 706, 138, 884)),
}


def _map_image(src):
    from PIL import Image
    if src == "bw":
        return np.asarray(Image.open(os.path.join(ROOT, "report", "phase1", "motor", "photos", "hvh250_map.png")).convert("RGB")).astype(float)
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", "300", "-png", "-f", "2", "-l", "2", "-x", "0", "-y", "0", "-W", "1100", "-H",
                        "1150", os.path.join(DS, "Remy_HVH250-090-SOM_DataSheet.pdf"), os.path.join(d, "m")], check=True)
        im = Image.open(os.path.join(d, os.listdir(d)[0])).convert("RGB")
    return np.asarray(im.crop((150, 300, 1150, 1150))).astype(float)


def digitise_motor_map(src="remy", step=3):
    """Efficiency map -> arrays (n_rpm, T_Nm, eta), by colour: each map pixel is matched to the nearest colour-bar colour;
    contour lines, grid, white and antialiased edges are rejected.  Axis calibration from the gridlines (MAPS)."""
    m, a = MAPS[src], _map_image(src)
    bar = a[:, m["cb_x"]]
    rows = np.where(bar.max(1) - bar.min(1) > 60)[0]
    y0, y1 = rows.min(), rows.max()
    ys = np.arange(y0, y1 + 1)
    if m["cb"] is None:                                          # Remy: bar ends are the 94 / 74 % labels
        val = 94 - 20 * (ys - y0) / (y1 - y0)
    else:
        ya, va, yb, vb = m["cb"]
        val = np.minimum(95.8, va + (vb - va) * (ys - ya) / (yb - ya))
    cb_rgb = bar[y0:y1 + 1]
    n, T, eta = [], [], []
    ylo, yhi, xlo, xhi = m["box"]
    for y in range(ylo, yhi, step):
        for x in range(xlo, xhi, step):
            p = a[y, x]
            if p.max() - p.min() < 60:
                continue
            d2 = ((cb_rgb - p) ** 2).sum(1)
            k = d2.argmin()
            if d2[k] > 600:
                continue
            n.append(m["n0"] + (x - m["x0"]) / m["kx"])
            T.append(m["T0"] + (m["y0"] - y) / m["ky"])
            eta.append(val[k] / 100)
    n, T, eta = np.array(n), np.array(T), np.array(eta)
    k = (n > 300) & (T > 5)
    return n[k], T[k], eta[k]


class Motor:
    """HVH250-090, oil-cooled.  loss(T, n) [W] in motoring; heat to oil = loss."""
    T_PEAK, T_CONT = 315.0, 210.0
    # corner power vs DC bus, read by eye from the 090S sheet (kW at V): peak and continuous
    P_PK_PTS = [(200, 45), (400, 98), (600, 148), (700, 180)]
    P_CO_PTS = [(400, 66), (500, 97), (600, 120), (700, 140)]
    KE_PTS = [(-40, 50.0), (160, 36.0)]                      # Vrms/krpm vs rotor temperature (Remy sheet)
    T_REF = 90.0

    def __init__(self, src="cons", c=None):
        self.src = src
        base = "bw" if src == "cons" else src
        k = MOTOR_FIT["cons_K"] if src == "cons" else 1.0
        self.c = c if c is not None else np.array(MOTOR_FIT[base]["c"]) * k
        self.env = MOTOR_FIT.get(base, {}).get("envelope")
        v = np.array(self.P_PK_PTS, float)
        self.a_pk = (v[:, 0] @ v[:, 1]) / (v[:, 0] @ v[:, 0]) * 1e3      # W/V, least squares through 0
        v = np.array(self.P_CO_PTS, float)
        self.a_co = (v[:, 0] @ v[:, 1]) / (v[:, 0] @ v[:, 0]) * 1e3

    @staticmethod
    def basis(T, n):
        w = np.asarray(n) * RPM
        T = np.asarray(T, float)
        return np.stack([np.ones_like(w), T ** 2, w, w ** 2, w ** 3, T * w ** 2], -1)

    def kE(self, Tr):
        (t0, k0), (t1, k1) = self.KE_PTS
        return k0 + (k1 - k0) * (Tr - t0) / (t1 - t0)

    def loss(self, T, n, T_wind=None, T_rotor=None):
        b = self.basis(abs(np.asarray(T, float)), n)
        parts = b * self.c
        if T_wind is not None or T_rotor is not None:
            f = (1 + 0.00393 * ((T_wind if T_wind is not None else self.T_REF) - self.T_REF)) \
                * (self.kE(self.T_REF) / self.kE(T_rotor if T_rotor is not None else self.T_REF)) ** 2
            parts = parts.copy()
            parts[..., 1] *= f
        return parts.sum(-1)

    def eta(self, T, n, **kw):
        P = np.asarray(T) * np.asarray(n) * RPM
        return P / (P + self.loss(T, n, **kw))

    def T_max(self, n, V_dc=650.0, peak=True):
        Tc, a = (self.T_PEAK, self.a_pk) if peak else (self.T_CONT, self.a_co)
        w = np.maximum(np.asarray(n, float) * RPM, 1e-9)
        return np.minimum(Tc, a * V_dc / w)

    def at_power(self, P, n, **kw):
        """Loss and efficiency at mechanical power P [W] and speed n [rpm]; flags if outside the peak envelope."""
        T = P / (n * RPM)
        in_map = None
        if self.env:
            en, eT = np.array(self.env).T
            in_map = bool(en.min() <= n <= en.max() and T <= np.interp(n, en, eT))
        return dict(T=T, loss=float(self.loss(T, n, **kw)), eta=float(self.eta(T, n, **kw)), in_map=in_map,
                    within_peak=bool(T <= self.T_max(n, peak=True)), within_cont=bool(T <= self.T_max(n, peak=False)))


def map_envelope(n, T, bin_rpm=250):
    """Max digitised torque per speed bin -> [(n_centre, T_max)], used to flag extrapolation."""
    edges = np.arange(0, n.max() + bin_rpm, bin_rpm)
    return [(float(e + bin_rpm / 2), float(T[(n >= e) & (n < e + bin_rpm)].max()))
            for e in edges if ((n >= e) & (n < e + bin_rpm)).any()]


def cons_factor():
    """K = sqrt(median Remy/BW loss ratio) on a 250 rpm x 10 N m grid inside both maps' envelopes."""
    r, b = Motor("remy"), Motor("bw")
    er, eb = np.array(r.env).T, np.array(b.env).T
    rat = [r.loss(T, n) / b.loss(T, n) for n in range(1000, 8001, 250) for T in range(20, 301, 10)
           if er[0].min() <= n <= er[0].max() and T <= np.interp(n, *er) and T <= np.interp(n, *eb)]
    p25, med, p75 = np.percentile(rat, [25, 50, 75])
    return float(math.sqrt(med)), dict(median=float(med), p25=float(p25), p75=float(p75), n=len(rat))


def fit_motor(n, T, eta):
    """Non-negative least squares of the loss coefficients to (n, T, eta) points (map or dyno data); residual in the loss
    itself, P (1/eta - 1) [W] (D103, 12-03; was 1/eta - 1, which weights by 1/P and left the fit 0.24-0.79 kW low on average
    at >= 5000 rpm, >= 40 kW; now +0.01 / +0.05 kW there).  Non-negative keeps every term physical."""
    from scipy.optimize import nnls
    P = T * n * RPM
    B = Motor.basis(T, n)
    c, _ = nnls(B, P * (1 / eta - 1))
    pred = P / (P + B @ c)
    op = (n >= 5000) & (P >= 40e3)
    bias_op = float(np.mean(B[op] @ c - P[op] * (1 / eta[op] - 1))) if op.any() else None
    return dict(c=c.tolist(), envelope=map_envelope(n, T), rms_eta=float(np.sqrt(np.mean((pred - eta) ** 2))),
                max_abs_eta=float(np.abs(pred - eta).max()), n_points=int(len(n)), basis="loss [W]", bias_op_W=bias_op)


# ------------------------------------------------------------------------------------------------------------------ pumps
class PDPump:
    """Positive-displacement (gerotor) pump (D93, 12-02; family checks in component-model notes (Family checks)).
    Flow: Q = D n - Q_slip, Q_slip = K_s dp / mu_ref (mu_ref / mu)^a.  a = 0.66 from the measured slip of an automotive
    electric gerotor pump at 30-110 C (Schumacher et al. 2024, Appl. Sci. 14, 6723, Fig. 7; slip independent of speed);
    a = 1 is laminar slip (the D62 model).  D and K_s fitted to the datasheet chart at mu_ref (concentric200).
    Torque, Wilson form fitted to the same pump's measured overall efficiency (20 points, 15 % rms):
    T = D_rad dp + C_v mu omega D_rad + T_f, T_f = f_p C_0 D_rad dp + f_c c_0 (D / D_ref): C_v = 1.51e4, C_0 = 0.219 (at 5 bar),
    c_0 = 0.0244 N m at D_ref = 1.4 cm3/rev.  Whether the fitted constant loss is Coulomb friction (scales with dp) or a
    constant torque is not separable at one pressure: default f_p = f_c = 0.5 (midpoint of the two readings), pessimistic
    1 / 1.  P_el = T omega / eta_mc, eta_mc (motor + controller) 0.80 ASSUMED.  eta_hmd given -> old model P_el = D n dp / eta_hmd."""
    C_V, C_0, c_0, D_REF = 1.51e4, 0.219, 0.0244, 1.4e-6

    def __init__(self, D, K_s, n_max, name="", mu_ref=35e-6 * 860.0, a=0.66, eta_mc=0.80, f_p=0.5, f_c=0.5, eta_hmd=None, n_min=0.0):
        self.D, self.K_s, self.n_max, self.n_min, self.name = D, K_s, n_max, n_min, name
        self.mu_ref, self.a, self.eta_mc, self.f_p, self.f_c, self.eta_hmd = mu_ref, a, eta_mc, f_p, f_c, eta_hmd

    def slip(self, dp, mu):
        return self.K_s * dp / self.mu_ref * (self.mu_ref / mu) ** self.a

    def speed(self, Q_lpm, dp, fluid="AC-110", T=40.0):
        mu = F.props(fluid, T)["mu"]
        return (Q_lpm * LPM + self.slip(dp, mu)) / self.D * 60

    def flow(self, n, dp, fluid="AC-110", T=40.0):
        mu = F.props(fluid, T)["mu"]
        return max(0.0, self.D * n / 60 - self.slip(dp, mu)) / LPM

    def power(self, Q_lpm, dp, fluid="AC-110", T=40.0):
        mu = F.props(fluid, T)["mu"]
        n = self.speed(Q_lpm, dp, fluid, T)
        w = n * 2 * math.pi / 60
        Dr = self.D / (2 * math.pi)
        if self.eta_hmd is not None:
            P, eta_hm = self.D * n / 60 * dp / self.eta_hmd, None
        else:
            Tq = Dr * dp + self.C_V * mu * w * Dr + self.f_p * self.C_0 * Dr * dp + self.f_c * self.c_0 * self.D / self.D_REF
            P, eta_hm = Tq * w / self.eta_mc, Dr * dp / Tq
        return dict(n=n, P_el=P, eta_vol=Q_lpm / (self.D * n / 60 / LPM), eta_hm=eta_hm, feasible=bool(self.n_min <= n <= self.n_max))


def concentric200(a=0.66, eta_mc=0.80, eta_hmd=None):
    """Concentric 200 Series e-OP, D and K_s fitted (fit_pd_pump) to the datasheet chart "Flow vs deltaP, Shell Spirax S6 95 [°C]"
    (Concentric_200Series_eOP_Datasheet.pdf p. 1; 6 speeds 1000-3500 rpm x 0.6-5.0 bar, digitised by digitise_concentric200.py ->
    concentric200_chart.json; D111, round-7 chair C1).  Chart oil viscosity ASSUMED: ATF class 35 cSt at 40 C and 7.0 cSt at 100 C
    (grade not given; Walther line) -> about 7.7 cSt at 95 C, density 800 kg/m3; the slip scales (mu_ref/mu)^a from there."""
    with open(projpaths.res("concentric200_chart.json")) as fh:
        ch = json.load(fh)
    dp = np.array(ch["dp_bar"]) * 1e5
    n, d, q = zip(*[(float(k), p, v) for k, vs in ch["flow_lpm"].items() for p, v in zip(dp, vs)])
    mu_ref = ATF_NU95 * 1e-6 * 800.0
    f = fit_pd_pump(n, d, q, [mu_ref] * len(n))
    return PDPump(f["D"], f["K_s"], 3500.0, "Concentric 200 e-OP", mu_ref=mu_ref, a=a, eta_mc=eta_mc, eta_hmd=eta_hmd,
                  n_min=250.0)                              # datasheet speed range 250-3500 rpm


_W = [(40.0, 35.0), (100.0, 7.0)]                          # ASSUMED ATF class viscosity [C, cSt] for the chart oil
_wx = [math.log10(T + 273.15) for T, _ in _W]
_wy = [math.log10(math.log10(v + 0.7)) for _, v in _W]
_wB = (_wy[1] - _wy[0]) / (_wx[1] - _wx[0])
ATF_NU95 = 10 ** (10 ** (_wy[0] + _wB * (math.log10(95 + 273.15) - _wx[0]))) - 0.7   # ASTM D341 (Walther), cSt


def fit_pd_pump(n, dp, Q_lpm, mu, P_el=None):
    """Bench data -> D, K_s (and eta_hmd if P_el given).  Arrays: n [rpm], dp [Pa], Q [L/min], mu [Pa s]."""
    A = np.stack([np.asarray(n) / 60, -np.asarray(dp) / np.asarray(mu)], 1)
    (D, K_s), *_ = np.linalg.lstsq(A, np.asarray(Q_lpm) * LPM, rcond=None)
    out = dict(D=D, K_s=K_s)
    if P_el is not None:
        out["eta_hmd"] = float(np.mean(D * np.asarray(n) / 60 * np.asarray(dp) / np.asarray(P_el)))
    return out


def hi_967(nu_cst, Q_m3h, H_m, N_rpm, q_ratio=1.0):
    """ANSI/HI 9.6.7-2010 viscosity correction (SI form): B = 16.5 nu^0.5 H^0.0625 / (Q^0.375 N^0.25), nu cSt, H m, Q m3/h at
    the best-efficiency point; no correction for B <= 1."""
    B = 16.5 * nu_cst ** 0.5 * H_m ** 0.0625 / (Q_m3h ** 0.375 * N_rpm ** 0.25)
    if B <= 1.0:
        return dict(B=B, C_Q=1.0, C_H=1.0, C_eta=1.0)
    CQ = math.exp(-0.165 * math.log10(B) ** 3.15)
    return dict(B=B, C_Q=CQ, C_H=1 - (1 - CQ) * q_ratio ** 0.75, C_eta=B ** (-(0.0547 * B ** 0.69)))


class CentrifugalPump:
    """dp(Q, s) = a0 s^2 + a1 s Q + a2 Q^2  (Q in L/min, dp in Pa, s = speed fraction; water / WEG curve); eta parabola
    around Q_bep s.  With `fluid` the HI 9.6.7 viscosity correction is applied (D93): the water curve must deliver Q / C_Q
    at dp / C_H, and the efficiency is multiplied by C_eta; B at the speed-scaled best-efficiency point, N = s n_max
    (n_max 5900 rpm = CWA400 top speed, ASSUMED for the eP80)."""

    def __init__(self, a, eta_max, Q_bep, name="", n_max=5900.0):
        self.a, self.eta_max, self.Q_bep, self.name, self.n_max = a, eta_max, Q_bep, name, n_max

    def dp(self, Q, s=1.0):
        a0, a1, a2 = self.a
        return a0 * s * s + a1 * s * Q + a2 * Q * Q

    def speed_for(self, Q, dp):
        a0, a1, a2 = self.a
        s = (-a1 * Q + math.sqrt((a1 * Q) ** 2 - 4 * a0 * (a2 * Q * Q - dp))) / (2 * a0)
        return s

    def power(self, Q, dp, fluid=None, T=30.0):
        c = dict(C_Q=1.0, C_H=1.0, C_eta=1.0, B=None)
        s = self.speed_for(Q, dp)
        if fluid is not None:
            p = F.props(fluid, T)
            for _ in range(20):
                H = self.dp(self.Q_bep * s, s) / (p["rho"] * 9.81)
                c = hi_967(p["nu"] * 1e6, self.Q_bep * s * 0.06, H, self.n_max * s, Q / (self.Q_bep * s))
                s = self.speed_for(Q / c["C_Q"], dp / c["C_H"])
        q = Q / c["C_Q"] / (self.Q_bep * s)
        eta = max(0.15, self.eta_max * (1 - (q - 1) ** 2)) * c["C_eta"]
        return dict(s=s, eta=eta, P_el=dp * Q * LPM / eta, feasible=bool(s <= 1.0), hi=c)


# Pierburg CWA400 max-speed curve at 12.5 V, WEG 50/50 80 C (chart read by eye; * = printed values)
CWA400_PTS = [(0, 0.82e5), (30, 0.88e5), (70, 0.915e5), (110, 0.90e5), (150, 0.85e5), (180, 0.73e5), (220, 0.55e5)]


def fit_centrifugal(Q, dp):
    """Max-speed curve points (s = 1) -> (a0, a1, a2)."""
    Q = np.asarray(Q, float)
    a, *_ = np.linalg.lstsq(np.stack([np.ones_like(Q), Q, Q * Q], 1), np.asarray(dp, float), rcond=None)
    return a.tolist()


def ep80():
    a0, a1, a2 = fit_centrifugal(*zip(*CWA400_PTS))
    qs = np.linspace(0, 220, 221)
    hmax = max(a0 + a1 * q + a2 * q * q for q in qs)
    kH, kQ = 2e5 / hmax, 235 / 220                        # eP80 platform: max 2 bar, max 235 L/min
    return CentrifugalPump((a0 * kH, a1 * kH / kQ, a2 * kH / kQ ** 2), 0.48, 150 * kQ, "MAHLE eP80 (CWA400 shape)")


# --------------------------------------------------------------------------------------------------------------- radiator
# HYDAC OK-ELD family model (P4 adopted 12-02, D92; derivation and checks in `report/phase2/component_remodel/component_remodel_notes.typ`, Family checks
# §5).  The prototype basis UA 300 W/K at 10 L/min (D52, calc/phase1/cooling/radiator_catalogue.py) was read from the OK-ELD 4
# curve: the OK-ELD 4.5 curve starts at 10.8 L/min.  Here all sizes 2-6 of the catalogue chart (embedded image, dT 40 K, test
# oil) are fitted together with cross-flow eps-NTU and each size's fan air flow; 1/UA = 1/(A V^m) + 1/B_air, one m for the family.
# The loop uses an effective UA on its own basis (C_air -> infinity: T_out = T_amb + (T_in - T_amb) exp(-UA/C)), taken at the
# LOWER bound of the unknowns: oil side in AC-110 without viscosity credit (laminar thermally developing, Leveque) and the
# air-flow fraction (0.6 / 0.8 / 1.0 x rated fan flow) that gives the least UA.  AC-110 at 65 C.
HYDAC = os.path.join(DS, "Hydac_OK-ELD_E5805-3-08-16.html")
AIR = {"OK-ELD 2": 910, "OK-ELD 3": 1338, "OK-ELD 4": 2052, "OK-ELD 4.5": 2284, "OK-ELD 5": 3581, "OK-ELD 6": 5020}   # m3/h
X0, KX, Y0, KY = 92.5, 2.825, 580.5, 11.275          # chart px: x = X0 + KX Q[L/min], y = Y0 - KY P[kW]


def hydac_curves():
    """Red curves of the capacity chart (5th embedded image).  Order at 30 L/min top-down: 6, 5, 4.5, 4, 3, 2, 1.5, 1, 0
    (label positions, as radiator_catalogue.py); each curve tracked column by column to the nearest red cluster."""
    from PIL import Image
    t = open(HYDAC, errors="ignore").read()
    img = re.findall(r'src="data:image/png;base64,([^"]+)"', t)[4]
    im = np.asarray(Image.open(io.BytesIO(base64.b64decode(img))).convert("RGB")).astype(int)
    red = (im[:, :, 0] > 170) & (im[:, :, 1] < 110) & (im[:, :, 2] < 110)

    def clusters(x):
        ys = np.where(red[120:590, x])[0] + 120
        cl = []
        for y in ys:
            if cl and y - cl[-1][-1] <= 2:
                cl[-1].append(y)
            else:
                cl.append([y])
        return [float(np.mean(c)) for c in cl]
    names = ["OK-ELD 6", "OK-ELD 5", "OK-ELD 4.5", "OK-ELD 4", "OK-ELD 3", "OK-ELD 2"]
    x30 = int(round(X0 + KX * 30))
    c30 = clusters(x30)
    assert len(c30) == 9, c30
    cur, ends = {n: {} for n in names}, {n: {} for n in names}
    # follow each curve pixel column by pixel column (1 px = 0.35 L/min); a column is skipped for a curve when no cluster
    # lies within 4 px (black gridline over the red line) or two curves share one cluster; after 6 such columns in a row
    # the curve has ended.  Recorded: every 5 L/min, the first/last drawn point ("start"/"end"), and 11 / 12 L/min.
    for direction in (1, -1):
        last, miss = dict(zip(names, c30[:6])), {n: 0 for n in names}
        for x in range(x30, int(X0 + KX * 180) + 1 if direction > 0 else int(X0 + KX * 10) - 1, direction):
            cs = clusters(x)
            near = {n: min(cs, key=lambda c: abs(c - last[n])) for n in last if cs}
            prev = dict(last)
            for n in list(last):
                y = near.get(n)
                owner = min((m for m in near if near[m] == y), key=lambda m: abs(y - prev[m])) if y is not None else None
                if y is None or abs(y - last[n]) > 4 or owner != n:
                    miss[n] += 1
                    if miss[n] > 6:
                        last.pop(n)
                    continue
                miss[n], last[n] = 0, y
                Q = (x - X0) / KX
                ends[n]["start" if direction < 0 else "end"] = (round(Q, 2), (Y0 - y) / KY)
                for q in [5 * round(Q / 5), 11, 12]:
                    if abs(Q - q) < 0.18 and 10 <= q <= 180:
                        cur[n][q] = (Y0 - y) / KY
    for n in ("OK-ELD 6", "OK-ELD 5"):                       # these two start at 30 L/min
        cur[n] = {q: v for q, v in cur[n].items() if q >= 30}
        ends[n]["start"] = (30.0, cur[n][30])
    return cur, ends


def eps_cross(NTU, Cr):
    """Cross-flow, both fluids unmixed (Incropera, approximate)."""
    if Cr < 1e-9:
        return 1 - math.exp(-NTU)
    return 1 - math.exp(NTU ** 0.22 / Cr * (math.exp(-Cr * NTU ** 0.78) - 1))


RHO_T, CP_T, K_T = 870.0, 1900.0, 0.13
RHOA, CPA = 1.15, 1007.0


def P01(ua, V, Cair, rhocp=RHO_T * CP_T):
    Coil = rhocp * V * LPM
    Cmin, Cmax = min(Coil, Cair), max(Coil, Cair)
    return eps_cross(ua / Cmin, Cmin / Cmax) * Cmin


def fit_radiator(cur, phi=0.8):
    sizes = list(cur)
    data = [(s, q, kw * 1e3 / 40) for s in sizes for q, kw in sorted(cur[s].items())]

    def ua(p, s, V):
        A, Bair = math.exp(p[1 + 2 * sizes.index(s)]), math.exp(p[2 + 2 * sizes.index(s)])
        return 1 / (1 / (A * V ** p[0]) + 1 / Bair)

    def res(p):
        return [P01(ua(p, s, V), V, phi * AIR[s] / 3600 * RHOA * CPA) / y - 1 for s, V, y in data]
    x0 = [0.5] + [v for s in sizes for v in (math.log(150), math.log(20 * AIR[s] ** 0.8))]
    r = least_squares(res, x0, bounds=([0.05] + [-5, -5] * len(sizes), [1.2] + [15, 15] * len(sizes)))
    return dict(m=float(r.x[0]), p=r.x.tolist(), sizes=sizes, rms=float(np.sqrt(np.mean(r.fun ** 2))),
                max=float(np.max(np.abs(r.fun))), ua=lambda s, V, f=1.0: 1 / (1 / (f * math.exp(r.x[1 + 2 * sizes.index(s)]) * V ** r.x[0])
                                                                          + 1 / math.exp(r.x[2 + 2 * sizes.index(s)])),
                Bair={s: math.exp(r.x[2 + 2 * i]) for i, s in enumerate(sizes)})


def oil_factor(T, m, nu_t=30e-6, law="turb"):
    """AC-110 / test-oil ratio of the oil-side h at equal flow.  'turb': Nu ~ Re^m Pr^1/3 (m from the family flow
    dependence) -> h ~ k^2/3 (rho c_p)^1/3 nu^(1/3-m); 'lam': thermally developing laminar flow (Leveque, Nu ~ (Re Pr d/L)^1/3)
    -> h ~ k^2/3 (rho c_p)^1/3, no viscosity effect.  The two bound the unknown oil-side regime."""
    p = F.ac110(T)
    e = (1 / 3 - m) if law == "turb" else 0.0
    return (p["k"] / K_T) ** (2 / 3) * (p["rho"] * p["cp"] / (RHO_T * CP_T)) ** (1 / 3) * (p["nu"] / nu_t) ** e

def fit_radiator_ua(size="OK-ELD 4.5", T=65.0, flows=(6.0, 8.0, 10.0, 12.0)):
    """Loop-basis effective UA [W/K] of `size` in AC-110 at T, lower bound over the air fraction, fitted UA = UA10 (V/10)^n."""
    cur, _ = hydac_curves()
    p = F.ac110(T)
    rc = p["rho"] * p["cp"]
    fits = {phi: fit_radiator(cur, phi) for phi in (0.6, 0.8, 1.0)}
    ua = []
    for V in flows:
        vals = []
        for phi, f in fits.items():
            Cair = phi * AIR[size] / 3600 * RHOA * CPA
            ua_a = f["ua"](size, V, oil_factor(T, f["m"], law="lam"))
            Coil = rc * V * LPM
            vals.append(-Coil * math.log(1 - P01(ua_a, V, Cair, rc) / Coil))
        ua.append(min(vals))
    n, lnA = np.polyfit(np.log(np.array(flows) / 10), np.log(ua), 1)
    fit_err = [u / (math.exp(lnA) * (V / 10) ** n) - 1 for u, V in zip(ua, flows)]
    return dict(UA10=float(math.exp(lnA)), n=float(n), flows=list(flows), UA=ua, fit_err=fit_err, T=T, size=size,
                family_m={str(k): v["m"] for k, v in fits.items()}, basis="lower bound: laminar oil side, least-UA air fraction")


def radiator_ua(V_lpm):
    """Radiator (HYDAC OK-ELD 4.5) effective UA [W/K] on the loop basis at oil flow V [L/min] (D92)."""
    return RAD_FIT["UA10"] * (V_lpm / 10.0) ** RAD_FIT["n"]


# ---------------------------------------------------------------------------------------------------------------- chiller
class Chiller:
    """Brazed-plate evaporator, refrigerant at T_evap; coolant side Martin (1996)."""
    L, W, T_PL, ENL, PHI, H_REF, K_PL, D_PORT = 0.105, 0.050, 0.4e-3, 1.17, math.radians(60), 3000.0, 200.0, 0.016
    ETA_II = None

    def __init__(self, N=None, B=None):
        self.N = N if N is not None else CHILLER_FIT["N"]
        self.B = B if B is not None else CHILLER_FIT["B"]      # channel gap [m], per object

    @property
    def dh(self):
        return 2 * self.B / self.ENL

    def martin(self, Re):
        p = self.PHI
        xi0 = 64 / Re if Re < 2000 else (1.8 * math.log10(Re) - 1.5) ** -2
        xi1 = 597 / Re + 3.85 if Re < 2000 else 39 / Re ** 0.289
        s = math.cos(p) / math.sqrt(0.18 * math.tan(p) + 0.36 * math.sin(p) + xi0 / math.cos(p)) \
            + (1 - math.cos(p)) / math.sqrt(3.8 * xi1)
        return s ** -2

    def run(self, fluid, T_in, V_lpm, T_evap=5.0, T_mean=None):
        """Duty [W], outlet [C], coolant dp [Pa], UA [W/K]; coolant properties at T_mean (default: mean of inlet and T_evap + 10 K)."""
        Tm = 0.5 * (T_in + T_evap + 10) if T_mean is None else T_mean
        p = F.props(fluid, Tm)
        n_ch = max(1, (self.N - 1) // 2)
        vdot = V_lpm * LPM
        u = vdot / (n_ch * self.W * self.B)
        Re = p["rho"] * u * self.dh / p["mu"]
        xi = self.martin(Re)
        Nu = 0.122 * p["Pr"] ** (1 / 3) * (xi * Re ** 2 * math.sin(2 * self.PHI)) ** 0.374
        h = Nu * p["k"] / self.dh
        A = 2 * n_ch * self.L * self.W * self.ENL
        UA = A / (1 / h + self.T_PL / self.K_PL + 1 / self.H_REF)
        C = vdot * p["rho"] * p["cp"]
        eps = 1 - math.exp(-UA / C)
        Q = eps * C * (T_in - T_evap)
        up = vdot / (math.pi / 4 * self.D_PORT ** 2)
        dp = xi * (self.L / self.dh) * p["rho"] * u ** 2 / 2 + 1.5 * p["rho"] * up ** 2 / 2
        return dict(Q=Q, T_out=T_in - Q / C, dp=dp, UA=UA, h=h, Re=Re, eps=eps)

    @staticmethod
    def cop(T_amb, T_evap=5.0, eta_II=None):
        eta_II = eta_II if eta_II is not None else CHILLER_FIT["eta_II"]
        Te, Tc = T_evap + 273.15, T_amb + 15 + 273.15
        return eta_II * Te / (Tc - Te)


def calibrate_chiller(Q_rating=12e3, dp_rating=10e3, T_in=35.0, V_lpm=10.0, T_evap=5.0):
    """Plate count N and gap B so that the WEG rating gives Q_rating (8-10 kW class) and dp_rating (team survey 5-15 kPa
    in WEG, cooling_notes tab-chiller-req).  Gap search 0.6-2.0 mm; a gap below 1 mm breaks the DOE 1 mm rule (flagged)."""
    best = None
    for B in np.arange(0.6e-3, 2.01e-3, 0.05e-3):
        B = float(B)
        for N in range(5, 301, 2):
            if Chiller(N, B).run("WEG", T_in, V_lpm, T_evap)["Q"] >= Q_rating:
                break
        dp = Chiller(N, B).run("WEG", T_in, V_lpm, T_evap)["dp"]
        if best is None or abs(math.log(dp / dp_rating)) < abs(math.log(best[2] / dp_rating)):
            best = (float(B), N, dp)
    B, N = best[0], best[1]
    # COP points [S13]: 3.5 at 25 C, 2.5 at 40 C ambient
    car = [(T + 288.15 - 278.15) for T in (25, 40)]
    eta = [c * dT / 278.15 for c, dT in zip((3.5, 2.5), car)]
    return dict(N=N, B=B, eta_II=float(np.mean(eta)), eta_II_points=eta, meets_1mm_rule=bool(B >= 1e-3))


def fit_chiller_UA(meas, fluid="AC-110"):
    """Bench points [(T_in, V_lpm, T_evap, Q_meas)] -> refrigerant-side h that best matches (plate count kept).
    Fits on its own instance; apply the result with `ch.H_REF = ...` (the class default stays 3000 W/m2K)."""
    ch = Chiller()

    def res(x):
        ch.H_REF = float(x[0])
        return [ch.run(fluid, Ti, V, Te)["Q"] - Qm for Ti, V, Te, Qm in meas]
    r = least_squares(res, [3000.0], bounds=(200, 50000))
    return dict(H_REF=float(r.x[0]))


# ---------------------------------------------------------------------------------------------------------------- battery
def digitise_batemo():
    """13 constant-power discharges of the BYD Blade 2.0 at 25 C from the Cell Explorer SVGs (exact coordinates).
    Axis maps from the SVG tick labels: energy x0 65 / 153.143 px per kW, y 366 at 150 Wh, 86.857 px per 100 Wh;
    thermal x0 56 / 155.714 px per kW, y 366 at 20 C, 121.6 px per 20 K; runtime x0 82 / 148.286 px per kW,
    y 366 at 100 s, 101.333 px per decade."""
    import re
    t = open(os.path.join(DS, "Batemo_CellExplorer_BYD-Blade-2-0.html"), errors="ignore").read()
    out = {}
    for key, (x0, kx) in dict(energie=(65, 0.153143), thermik=(56, 0.155714), laufzeit=(82, 0.148286)).items():
        pts = re.findall(rf'href="#cell-{key}-m-kreis" style="--mx:([\d.]+);--my:([\d.]+)', t)
        out[key] = [((float(x) - x0) / kx, float(y)) for x, y in pts]
    P = np.array([p for p, _ in out["energie"]])
    E = np.array([150 + (366 - y) / 0.86857 for _, y in out["energie"]])
    Ts = np.array([20 + (366 - y) / 6.08 for _, y in out["thermik"]])
    t = np.array([10 ** (2 + (366 - y) / 101.333) for _, y in out["laufzeit"]])
    return dict(P=P, E_Wh=E, T_surf=Ts, t_s=t)


# generic LFP open-circuit voltage (SOC, V), ASSUMED shape; shifted so the model C/10 mean matches 3.24 V
OCV_LFP = [(0.0, 2.50), (0.02, 2.95), (0.05, 3.12), (0.10, 3.19), (0.20, 3.23), (0.30, 3.255), (0.40, 3.265),
           (0.50, 3.27), (0.60, 3.28), (0.70, 3.295), (0.80, 3.30), (0.90, 3.315), (0.95, 3.33), (0.98, 3.37), (1.0, 3.45)]


class Cell:
    """BYD Blade 2.0.  Voltage: OCV - R0 - R1||C1.  Heat: q = R_h I^2 + b I asinh(I/I0) (energy-balance fit).  x Arrhenius.
    Thermal (bench validation only): core and surface nodes, half the heat capacity each, R_c between them, hA to 25 C air."""
    Q_AH, M, CP, EA, V_CUT, T_CUT = 140.88, 2.50, 1420.0, 20.4e3, 2.5, 80.0

    def __init__(self, p=None, heat=None):
        p = p if p is not None else CELL_FIT["p"]
        self.R0, self.R1, self.tau, self.dV, self.hA, self.R_c = p
        self.R_h, self.b_h, self.I0 = heat if heat is not None else CELL_FIT["heat"]

    def ocv(self, soc):
        s, v = zip(*OCV_LFP)
        return float(np.interp(soc, s, v)) + self.dV

    def rfac(self, T):
        return math.exp(self.EA / 8.314 * (1 / (T + 273.15) - 1 / 298.15))

    def heat(self, I, T=25.0):
        """Heat [W] at cell current I [A] and cell temperature T [C] - the value for the loop model."""
        I = abs(I)
        return (self.R_h * I * I + self.b_h * I * math.asinh(I / self.I0)) * self.rfac(T)

    def discharge_cp(self, P, T_amb=25.0, dt=None):
        """Constant-power discharge from full; returns (E_Wh, t_s, T_surface_max)."""
        dt = dt or self.Q_AH * 3600 * 3.2 / max(P, 1.0) / 600      # ~600 steps per full discharge
        soc, v1, Tc, Ts, t, E, Tmax = 1.0, 0.0, T_amb, T_amb, 0.0, 0.0, T_amb
        C2 = 0.5 * self.M * self.CP
        while True:
            f = self.rfac(Tc)
            ocv = self.ocv(soc) - v1
            disc = ocv * ocv - 4 * self.R0 * f * P
            if disc <= 0:
                break
            I = (ocv - math.sqrt(disc)) / (2 * self.R0 * f)
            V = ocv - I * self.R0 * f
            if V <= self.V_CUT or Ts >= self.T_CUT or soc <= 0 or not math.isfinite(V) or t > 2e6:
                break
            e = math.exp(-dt / self.tau)                            # exact update of the RC branch
            v1 = v1 * e + I * self.R1 * f * (1 - e)
            qc = (Tc - Ts) / self.R_c
            Tc += dt * (self.heat(I, Tc) - qc) / C2
            Ts += dt * (qc - self.hA * (Ts - T_amb)) / C2
            soc -= I * dt / (self.Q_AH * 3600)
            E += V * I * dt / 3600
            t += dt
            Tmax = max(Tmax, Ts)
        return E, t, Tmax


def fit_cell_heat(data, P_max=1700.0):
    """Stage 1: heat from the energy balance.  For runs that deliver ~full charge (P <= P_max) the energy shortfall against
    C/10 is the heat: q = (E_C/10 - E(P)) / t at I = Q / t (charge delivered ~ capacity; at 1.7 kW the run gives ~93 %,
    so q is slightly overestimated).  q = R_h I^2 + b I asinh(I/I0): ohmic + charge-transfer (Butler-Volmer) overpotential
    heat; all 7 points within 4 % (u I + R I^2: +35 % at the lowest current; k I^n: +17 %)."""
    from scipy.optimize import curve_fit
    P, E, t = (np.asarray(data[k]) for k in ("P", "E_Wh", "t_s"))
    ref = E[np.argmin(np.abs(P - 45))]                            # C/10 run
    k = (P > 100) & (P <= P_max)
    I = Cell.Q_AH * 3600 / t[k]
    q = (ref - E[k]) * 3600 / t[k]
    f = lambda I, R, b, I0: R * I * I + b * I * np.arcsinh(I / I0)
    p, _ = curve_fit(f, I, q, p0=[3e-4, 0.03, 50], sigma=np.maximum(0.05 * q, 1), maxfev=20000)
    return dict(heat=[float(v) for v in p], I=I.tolist(), q=q.tolist())


def fit_cell(data, heat, x0=(2.9e-4, 1.5e-3, 270.0, 6e-4, 1.5, 0.07), maxfev=3000):
    """Stage 2 (heat fixed): voltage branch (R0, R1, tau, dV) and bench thermal (hA, R_c) to energy, runtime and surface
    temperature of all runs.  Nelder-Mead in log space (the cutoff makes the residuals step-like, which stops gradient
    methods).  Cost weights: 2 % energy, 2 % (log) runtime, 1 K."""
    from scipy.optimize import minimize
    P, E, t, Ts = (np.asarray(data[k]) for k in ("P", "E_Wh", "t_s", "T_surf"))
    keep = P > 10
    pos = [0, 1, 2, 4, 5]

    def unpack(z):
        x = np.array(z, float)
        x[pos] = np.exp(x[pos])
        return x

    def cost(z):
        x = unpack(z)
        if not -0.1 < x[3] < 0.1:
            return 1e9
        c, s = Cell(x, heat), 0.0
        for Pi, Ei, ti, Ti in zip(P[keep], E[keep], t[keep], Ts[keep]):
            Em, tm, Tm = c.discharge_cp(Pi)
            s += ((Em - Ei) / (0.02 * Ei)) ** 2 + (math.log10(max(tm, 1) / ti) / 0.02) ** 2 + (Tm - Ti) ** 2
        return s
    z = np.array(x0, float)
    z[pos] = np.log(z[pos])
    for _ in range(2):                                           # restart once (Nelder-Mead simplex collapse)
        r = minimize(cost, z, method="Nelder-Mead", options=dict(maxfev=maxfev, xatol=1e-4, fatol=1e-3, adaptive=True))
        z = r.x
    return dict(p=unpack(z).tolist(), cost=float(r.fun))


class Pack:
    """200S1P of Cell (D58)."""
    NS = 200

    def __init__(self, cell=None):
        self.cell = cell or Cell()

    def heat(self, P_batt, soc=0.5, T=25.0):
        V = self.NS * self.cell.ocv(soc)
        R = self.NS * (self.cell.R0 + self.cell.R1) * self.cell.rfac(T)        # steady voltage-drop resistance
        if V * V < 4 * R * P_batt:
            raise ValueError(f"pack cannot deliver {P_batt / 1e3:.0f} kW at {T:.0f} C (max {V * V / (4 * R) / 1e3:.0f} kW)")
        I = (V - math.sqrt(V * V - 4 * R * P_batt)) / (2 * R)
        return dict(I=I, Q=self.NS * self.cell.heat(I, T), V_term=V - I * R)


# --------------------------------------------------------------------------------------------------------------- inverter
class Inverter:
    """3-phase 2-level, 6 switches of the FS03MR12A6MA1B type (each = 3 of our 18 dies)."""
    RDS_T = [(25, 2.75), (50, 2.92), (75, 3.18), (100, 3.55), (125, 4.00), (150, 4.55)]   # mOhm at 400 A (table + chart)
    RDS_I_SLOPE = 9e-5                       # 1/A, relative, chart R_ds(I): 2.68 -> 2.87 mOhm from 50 to 800 A at 25 C
    E_TOT_150 = [(50, 4.2), (200, 18.0), (400, 38.4), (600, 59.0), (800, 83.0)]          # E_on + E_off [mJ], 600 V, 150 C
    EREC_400, V_REF, KV = 4.7e-3, 600.0, 1.3
    N_SW, N_DIE = 6, 18

    def __init__(self, f_sw=10e3, m=0.9, pf=0.9, run="mod_jetc_q3.33_c24"):
        self.f_sw, self.m, self.pf = f_sw, m, pf
        I, E = np.array(self.E_TOT_150, float).T
        (self.ea, self.eb), *_ = np.linalg.lstsq(np.stack([I, I * I], 1), E * 1e-3, rcond=None)
        T, R = np.array(self.RDS_T, float).T
        self.rc = np.polyfit(T, R * 1e-3, 2)
        tj = J("cfd_module")["runs"][run]["T_max_C"] + 3.63      # q3.33 = 10 L/min loop, q6.67 = 20 L/min (turbo)
        co = J("sens_AE_fd")["coef"]
        self.theta65, self.q_ref, self.S_Q, self.dTj_dTin = tj - 65.0, 100e3 * (1 / 0.98 - 1) / 18, co["S_Q"], co["dTj_dTin"]

    def rds(self, Tj, I):
        return float(np.polyval(self.rc, Tj)) * (1 + self.RDS_I_SLOPE * (I - 400))

    def losses(self, P_ac, V_dc=650.0, Tj=150.0):
        Vph = self.m * V_dc / (2 * math.sqrt(2))
        Ipk = math.sqrt(2) * P_ac / (3 * Vph * self.pf)
        p_cond = self.rds(Tj, Ipk / 2) * Ipk ** 2 / 4
        kv = (V_dc / self.V_REF) ** self.KV
        p_sw = self.f_sw * (self.ea * Ipk / math.pi + self.eb * Ipk ** 2 / 4) * kv
        p_rec = self.f_sw * self.EREC_400 * (Ipk / math.pi) / 400 * (V_dc / self.V_REF)
        per = p_cond + p_sw + p_rec
        Q = self.N_SW * per
        return dict(I_pk=Ipk, cond=p_cond, sw=p_sw, rec=p_rec, per_switch=per, Q=Q, Q_die=Q / self.N_DIE,
                    eta=P_ac / (P_ac + Q))

    def operate(self, P_ac, T_in=65.0, V_dc=650.0):
        """Electro-thermal solution: losses at T_j and T_j from the jetc CFD scaling."""
        Tj = 120.0
        for _ in range(50):
            L = self.losses(P_ac, V_dc, Tj)
            Tn = 65.0 + self.theta65 * (L["Q_die"] / self.q_ref) ** self.S_Q + self.dTj_dTin * (T_in - 65.0)
            if abs(Tn - Tj) < 0.01:
                break
            Tj = Tn
        return dict(L, Tj=Tn)


def fit_inverter_scale(meas, inv=None):
    """Measured inverter heat [(P_ac, V_dc, T_in, Q_meas)] -> one multiplier on switching energy (the least certain term)."""
    inv = inv or Inverter()
    ea, eb = inv.ea, inv.eb

    def res(x):
        inv.ea, inv.eb = ea * x[0], eb * x[0]
        return [inv.operate(P, Ti, V)["Q"] - Qm for P, V, Ti, Qm in meas]
    r = least_squares(res, [1.0], bounds=(0.2, 5))
    return dict(E_sw_scale=float(r.x[0]))


# ------------------------------------------------------------------------------------------------------------- fits/store
OUT = os.path.join(ROOT, "results", "phase2", "component_remodel", "component_models.json")
_store = json.load(open(OUT)) if os.path.exists(OUT) else {}
MOTOR_FIT = _store.get("motor", {}).get("fit", {})  # {"remy": {...}, "bw": {...}}
CHILLER_FIT = _store.get("chiller", {}).get("fit", {})
CELL_FIT = _store.get("battery", {}).get("fit", {})
RAD_FIT = _store.get("radiator", {}).get("fit", {})


def main():
    global MOTOR_FIT, CHILLER_FIT, CELL_FIT, RAD_FIT
    out = {}

    # motor (two map bounds)
    MOTOR_FIT, mot = {}, {}
    for src in ("remy", "bw", "cons"):
        if src == "cons":
            MOTOR_FIT["cons_K"], MOTOR_FIT["cons_ratio_stats"] = cons_factor()
            st = MOTOR_FIT["cons_ratio_stats"]
            m = Motor(src)
            print(f"MOTOR[cons] (default) = BW loss x {MOTOR_FIT['cons_K']:.3f} (Remy/BW loss ratio median {st['median']:.2f}, "
                  f"p25-p75 {st['p25']:.2f}-{st['p75']:.2f}, {st['n']} common grid points)")
        else:
            n, T, eta = digitise_motor_map(src)
            MOTOR_FIT[src] = fit_motor(n, T, eta)
            m = Motor(src)
            print(f"MOTOR[{src}] {MOTOR_FIT[src]['n_points']} map points, fit rms {MOTOR_FIT[src]['rms_eta']*100:.2f} %-pt, "
                  f"max {MOTOR_FIT[src]['max_abs_eta']*100:.2f}; map max {eta.max()*100:.1f} %; c = {np.round(m.c, 9).tolist()}")
        pts = {f"{P/1e3:.0f}kW_{r}rpm": m.at_power(P, r) for P in (55e3, 100e3, 150e3) for r in (4000, 6000, 8000)}
        for k, v in pts.items():
            print(f"   {k:14s} T {v['T']:6.1f} N m  loss {v['loss']/1e3:5.2f} kW  eta {v['eta']*100:5.2f} %  "
                  f"{'peak-OK' if v['within_peak'] else 'OUTSIDE peak'} {'cont-OK' if v['within_cont'] else '       '} "
                  f"{'' if v['in_map'] else 'EXTRAPOLATED (outside map)'}")
        mot[src] = dict(points=pts)
    m = Motor("cons")
    hot = m.at_power(100e3, 6000, T_wind=150, T_rotor=150)
    print(f"   envelope at 650 V: corner peak {m.a_pk*650/1e3:.0f} kW / cont {m.a_co*650/1e3:.0f} kW; cons 100 kW 6000 rpm at "
          f"150 C winding+rotor: loss {hot['loss']/1e3:.2f} kW (vs {mot['cons']['points']['100kW_6000rpm']['loss']/1e3:.2f} at 90 C)")
    out["motor"] = dict(fit=MOTOR_FIT, maps=mot, a_pk_W_per_V=m.a_pk, a_co_W_per_V=m.a_co, hot_150C_100kW_6000=hot)

    # pumps
    cp = concentric200()
    pump = {}
    for lab, Q, dp, Tf in [("normal", 10, 51.3e3, 40), ("turbo", 20, 133.1e3, 40), ("cold", 6.2, 143.5e3, -20), ("spec_AC110_40C", 10, 2e5, 40)]:
        pump[lab] = cp.power(Q, dp, "AC-110", Tf)
    print(f"PUMP   Concentric 200: D {cp.D*1e6:.2f} cm3/rev, K_s {cp.K_s:.3e} m3")
    for k, v in pump.items():
        print(f"   {k:15s} n {v['n']:6.0f} rpm  eta_v {v['eta_vol']:.2f}  eta_hm {v['eta_hm']:.2f}  P_el {v['P_el']:6.1f} W  {'ok' if v['feasible'] else 'ABOVE 3500 rpm'}")
    ep = ep80()
    fc = ep.power(120, 187e3, "AC-110", 30.0)
    fc_water = ep.power(120, 187e3)
    cw = fit_centrifugal(*zip(*CWA400_PTS))
    print(f"PUMP   eP80 (CWA400 shape): shutoff {ep.dp(0)/1e3:.0f} kPa, 120 L/min max-speed head {ep.dp(120)/1e3:.0f} kPa; "
          f"FC point 120 L/min @ 187 kPa, AC-110 30 C (HI 9.6.7 B {fc['hi']['B']:.2f}): speed {fc['s']*100:.0f} %, P_el {fc['P_el']:.0f} W "
          f"(no viscosity correction: {fc_water['s']*100:.0f} %, {fc_water['P_el']:.0f} W)")
    out["pumps"] = dict(concentric200=dict(D=cp.D, K_s=cp.K_s, a=cp.a, eta_mc=cp.eta_mc, points=pump),
                        ep80=dict(a=list(ep.a), eta_max=ep.eta_max, Q_bep=ep.Q_bep, fc_point=fc), cwa400_fit=cw)

    # radiator (D92)
    RAD_FIT = fit_radiator_ua()
    print(f"RADIATOR OK-ELD 4.5 loop-basis UA = {RAD_FIT['UA10']:.0f} (V/10)^{RAD_FIT['n']:.3f} W/K (lower bound; fit error "
          f"{max(abs(e) for e in RAD_FIT['fit_err'])*100:.1f} %); UA at 6/8/10/12 L/min "
          + "/".join(f"{u:.0f}" for u in RAD_FIT["UA"]) + f"; family m {RAD_FIT['family_m']}")
    out["radiator"] = dict(fit=RAD_FIT)

    # chiller
    CHILLER_FIT = calibrate_chiller()
    ch = Chiller()
    rat = ch.run("WEG", 35, 10, 5)
    pts = {"sizing_6.0lpm_50.4C": ch.run("AC-110", 50.4, 6.0), "full_10lpm_50C": ch.run("AC-110", 50.0, 10.0),
           "turbo_15.8lpm_50C": ch.run("AC-110", 50.0, 15.8), "cold_10lpm_30C_dp": ch.run("AC-110", 30.0, 10.0)}
    print(f"CHILLER N {CHILLER_FIT['N']} plates, WEG rating {rat['Q']/1e3:.2f} kW (dp {rat['dp']/1e3:.1f} kPa, UA {rat['UA']:.0f} W/K); "
          f"eta_II {CHILLER_FIT['eta_II']:.3f} (COP 25/40 C: {ch.cop(25):.2f}/{ch.cop(40):.2f})")
    for k, v in pts.items():
        print(f"   {k:20s} Q {v['Q']/1e3:5.2f} kW  out {v['T_out']:5.1f} C  dp {v['dp']/1e3:5.1f} kPa  UA {v['UA']:5.0f} W/K  Re {v['Re']:6.1f}")
    print(f"   calibrated gap {ch.B*1e3:.2f} mm ({'meets' if CHILLER_FIT['meets_1mm_rule'] else 'BREAKS'} the DOE 1 mm rule)")
    out["chiller"] = dict(fit=CHILLER_FIT, geometry=dict(L=ch.L, W=ch.W, gap=ch.B, phi_deg=60, h_ref=ch.H_REF),
                          rating_WEG=rat, points=pts)

    # battery
    d = digitise_batemo()
    hf = fit_cell_heat(d)
    CELL_FIT = dict(heat=hf["heat"])
    CELL_FIT.update(fit_cell(d, hf["heat"]))
    c = Cell()
    print(f"BATTERY heat q = {c.R_h*1e3:.3f} mOhm I^2 + {c.b_h*1e3:.1f} mV I asinh(I/{c.I0:.1f} A) (25 C); voltage R0 {c.R0*1e3:.3f} + R1 {c.R1*1e3:.3f} mOhm, "
          f"tau {c.tau:.0f} s, dV {c.dV*1e3:+.1f} mV; bench hA {c.hA:.2f} W/K, R_c {c.R_c:.3f} K/W")
    for I, q in zip(hf["I"], hf["q"]):
        print(f"   energy-balance heat: I {I:5.0f} A  q {q:6.1f} W  model {c.heat(I):6.1f} W")
    rows = []
    for P, E, t, Ts in zip(d["P"], d["E_Wh"], d["t_s"], d["T_surf"]):
        if P < 10:
            continue
        Em, tm, Tm = c.discharge_cp(P)
        rows.append(dict(P=P, E=E, E_m=Em, t=t, t_m=tm, T=Ts, T_m=Tm))
        print(f"   P {P:6.0f} W  E {E:5.1f}/{Em:5.1f} Wh  t {t:7.0f}/{tm:7.0f} s  T_surf {Ts:4.1f}/{Tm:4.1f} C  (data/model)")
    pk = Pack(c)
    loop = {f"{P/1e3:.0f}kW": pk.heat(P / 0.98) for P in (55e3, 100e3, 150e3)}
    for k, v in loop.items():
        I_l = float(k[:-2]) * 1e3 / (0.98 * 650.0)                # the loop model's current basis
        v.update(I_loop=I_l, Q_loopbasis=200 * c.heat(I_l), Q_old=200 * I_l ** 2 * 1.25 * 0.65e-3)
        print(f"   pack {k}: own V/I: I {v['I']:.0f} A heat {v['Q']/1e3:.2f} kW | loop basis I {I_l:.0f} A: heat "
              f"{v['Q_loopbasis']/1e3:.2f} kW vs 1.25 x 0.65 mOhm {v['Q_old']/1e3:.2f} kW (25 C, SOC 50 %)")
    out["battery"] = dict(fit=CELL_FIT, energy_balance=hf, data_vs_model=rows, pack_heat_25C=loop)

    # inverter
    inv = Inverter()
    pts = {}
    for P in (55e3, 100e3, 150e3):
        for fs in (10e3, 20e3):
            inv.f_sw = fs
            pts[f"{P/1e3:.0f}kW_{fs/1e3:.0f}kHz"] = inv.operate(P, 65.0)
    inv.f_sw = 10e3
    # Switching-frequency limits at 150 kW (bisection for Tj = 150 C design target and 175 C device max)
    def f_sw_limit(P_ac, T_in, Tj_lim):
        lo, hi = 1e3, 60e3
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if Inverter(f_sw=mid).operate(P_ac, T_in)["Tj"] <= Tj_lim:
                lo = mid
            else:
                hi = mid
        return dict(f_sw_Hz=lo, f_sw_kHz=lo / 1e3, **Inverter(f_sw=lo).operate(P_ac, T_in))

    fsw_lim = {
        "65C_target_150C": f_sw_limit(150e3, 65.0, 150.0),
        "65C_max_175C": f_sw_limit(150e3, 65.0, 175.0),
        "65C_at_15kHz": Inverter(f_sw=15e3).operate(150e3, 65.0),
        "32.7C_loop_target_150C": f_sw_limit(150e3, 32.7, 150.0),
        "32.7C_loop_at_20kHz": Inverter(f_sw=20e3).operate(150e3, 32.7),
    }
    print(f"INVERTER E_tot = {inv.ea*1e6:.1f} uJ/A I + {inv.eb*1e9:.2f} nJ/A2 I^2; R_ds 25/150 C {inv.rds(25,400)*1e3:.2f}/{inv.rds(150,400)*1e3:.2f} mOhm")
    for k, v in pts.items():
        print(f"   {k:12s} I_pk {v['I_pk']:5.0f} A  per switch cond {v['cond']:5.1f} sw {v['sw']:5.1f} rec {v['rec']:4.1f} W  "
              f"Q {v['Q']/1e3:4.2f} kW  eta {v['eta']*100:5.2f} %  Q_die {v['Q_die']:5.1f} W  Tj {v['Tj']:5.1f} C (65 C in)")
    print(f"   150 kW f_sw limits (65 C in): 150 C target -> {fsw_lim['65C_target_150C']['f_sw_kHz']:.2f} kHz "
          f"(Q {fsw_lim['65C_target_150C']['Q']/1e3:.2f} kW); 175 C max -> {fsw_lim['65C_max_175C']['f_sw_kHz']:.2f} kHz; "
          f"at 15 kHz Tj = {fsw_lim['65C_at_15kHz']['Tj']:.1f} C; at 32.7 C loop in: 150 C -> {fsw_lim['32.7C_loop_target_150C']['f_sw_kHz']:.2f} kHz")
    out["inverter"] = dict(E_fit=[inv.ea, inv.eb], rds_poly=inv.rc.tolist(), points=pts, f_sw_limits_150kW=fsw_lim,
                           assumptions=dict(f_sw="10 kHz (20 kHz shown)", m=0.9, pf=0.9, KV=1.3))

    projpaths.dump(out, OUT)
    print(f"-> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
