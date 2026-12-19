"""Phase 1 thermal-hydraulic model: candidates A, B, C1, C2, D and the validation cases.

Per-die unit-cell resistance model (all R'' per die area, 25 mm^2):
    R''_j-f = R''_cond (calc/phase1/inverter_deprecated/stack.py, 45-deg spreading to fin root) + R''_conv + fluid heating term
    R''_conv = A_die / (h_b * A_eff)
        h_b   = effective heat transfer coefficient per unit BASE area of the cooled surface (pins + exposed base, fin efficiency)
        A_eff = A_fp + eta_plate * (A_cell - A_fp): heat reaches the fin root over the spread footprint A_fp; the base plate
                outside it acts as a fin of thickness t_base (straight-fin efficiency).
    T_j,max = T_in + (fluid heating seen by the hottest die) + Q_die * R''_j-f / A_die
Brief definition used for comparison: R''_th,j-f = (T_j,max - T_f,in) * A_die / Q_chip (includes coolant heating).

Geometry per die (Osman module, 30 x 34 mm DBC, 6 dies): unit cell CELL_L (flow direction, jet -> outlets) x CELL_W.
Basis (steps.md D8): AC-110, T_in 65 C, 113 W/die, <= 3.33 L/min/module, heat-sink dp <= 10 kPa (of 13.8 kPa DOE total,
3.8 kPa reserved for manifold/ports), jet/slot velocity <= 2 m/s (Osman erosion limit), flow-critical gaps >= 1 mm (D9).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math
import fluids
import stack
import correlations as co

K_CU = 383.5
A_DIE = 25e-6
N_DIE = 6
CELL_L = 15e-3
CELL_W = 34e-3 / 3
A_CELL = CELL_L * CELL_W
LPM = 1 / 60000.0

BASIS = dict(fluid="AC-110", T_in=65.0, Q_die=113.0, Qmod_cap=10 / 3 * LPM, dp_cap=10e3, v_max=2.0, gap_min=1e-3)
K_NOZ, K_OUT, OUT_SLOT_W = 1.5, 1.0, 1e-3


# ------------------------------------------------------------------ geometry helpers
def circ_pin(d):
    return dict(w=d, Dh=d, P=math.pi * d, Ac=math.pi * d * d / 4)


def ellip_pin(Dh, ab):
    """Ellipse with hydraulic diameter Dh and axis ratio a/b (flow along the major axis). Ramanujan perimeter."""
    # Dh = 4*pi*a*b / P ; with a = ab*b: solve for b
    r = ab
    Pn = math.pi * (3 * (r + 1) - math.sqrt((3 * r + 1) * (r + 3)))   # perimeter / b
    b = Dh * Pn / (4 * math.pi * r)
    a = r * b
    return dict(w=2 * b, Dh=Dh, P=Pn * b, Ac=math.pi * a * b, a=a, b=b)


def bank_gaps(pin, ST, SL):
    """Transverse and diagonal clear gaps of a staggered bank (frontal width w)."""
    SD = math.hypot(SL, ST / 2)
    return ST - pin["w"], SD - pin["w"]


# ------------------------------------------------------------------ building blocks
def pin_region(pin, ST, SL, Hf, V, NL, p, Pr_s, mu_w):
    """h_b (per base area), dp across NL rows, warnings, h (per wetted area)."""
    vmax = co.staggered_vmax(V, pin["w"], ST, SL)
    Re = p["rho"] * vmax * pin["Dh"] / p["mu"]
    Nu, warn = co.zukauskas_staggered(Re, p["Pr"], Pr_s, ST, SL, max(NL, 1))
    h = Nu * p["k"] / pin["Dh"]
    eta = co.fin_eff(h, pin["P"], pin["Ac"], K_CU, Hf)
    n_area = 1.0 / (ST * SL)                       # pins per m^2 of base
    hb = h * ((1 - n_area * pin["Ac"]) + eta * n_area * pin["P"] * Hf)
    eta_o = hb / (h * ((1 - n_area * pin["Ac"]) + n_area * pin["P"] * Hf))   # overall surface efficiency
    dp = co.gaddis_gnielinski_dp(vmax, pin["Dh"], ST, SL, max(NL, 1), p["rho"], p["mu"], mu_w)
    return hb, dp, warn, dict(h=h, eta=eta, eta_o=eta_o, Re_pin=Re)


def plate_eff_area(hb, A_fp, t_base):
    L = max((math.sqrt(A_CELL) - math.sqrt(A_fp)) / 2, 1e-9)
    m = math.sqrt(hb / (K_CU * t_base))
    eta = math.tanh(m * L) / (m * L)
    return A_fp + eta * (A_CELL - A_fp)


def conduction(stack_layers):
    rows, (ax, ay) = stack.stack_resistance(stack_layers, spreading=True)
    return sum(r for _, r in rows), ax * ay


# ------------------------------------------------------------------ candidate evaluation
def evaluate(cand, g, Qmod, basis=BASIS, stack_layers=None, t_base=0.8e-3):
    """Evaluate candidate `cand` with geometry dict g at module flow Qmod [m^3/s]. Returns result dict."""
    b = basis
    stack_layers = stack_layers or stack.DBC_STACK
    Rc, A_fp = conduction(stack_layers)
    Qc = Qmod / N_DIE
    warn, info = [], {}
    if cand == "D":
        return evaluate_D(g, b, Rc, A_fp, t_base)
    Ts_guess = b["T_in"] + 25.0
    for _ in range(3):                                         # property iteration on surface temperature
        p0 = fluids.props(b["fluid"], b["T_in"])
        dT_cell = b["Q_die"] / (Qc * p0["rho"] * p0["cp"])     # coolant rise across one die cell
        if cand == "A":                                        # 2 dies in series per lane, 3 lanes
            dT_lane = b["Q_die"] / ((Qmod / 3) * p0["rho"] * p0["cp"])
            T_ref = b["T_in"] + 1.5 * dT_lane                  # downstream (hottest) die, mean of its own rise
            T_dies = [b["T_in"] + 0.5 * dT_lane] * 3 + [T_ref] * 3
        else:
            T_ref = b["T_in"] + 0.5 * dT_cell
            T_dies = [T_ref] * N_DIE
        p = fluids.props(b["fluid"], T_ref)
        ps = fluids.props(b["fluid"], Ts_guess)
        warn = []
        if cand == "A":
            pin = circ_pin(g["d"])
            V = Qmod / (g["Hf"] * 34e-3)
            NL = 30e-3 / g["SL"]
            hb, dp_pins, w, info = pin_region(pin, g["ST"], g["SL"], g["Hf"], V, NL, p, ps["Pr"], ps["mu"])
            warn += w
            dp = dp_pins + 1.5 * p["rho"] * V ** 2 / 2
            v_crit = V
            gaps = bank_gaps(pin, g["ST"], g["SL"])
        elif cand == "B":
            D, H = g["dj"], g["H"]
            vj = Qc / (math.pi * D * D / 4)
            Re = p["rho"] * vj * D / p["mu"]
            r_eq = math.sqrt(A_CELL / math.pi)
            Nu, w = co.martin_single_round(Re, p["Pr"], H / D, r_eq / D)
            warn += w
            hb = Nu * p["k"] / D
            u = (Qc / 2) / (H * CELL_W)
            dp = (K_NOZ * p["rho"] * vj ** 2 / 2 + 12 * p["mu"] * (CELL_L / 2) * u / H ** 2
                  + K_OUT * p["rho"] * ((Qc / 2) / (OUT_SLOT_W * CELL_W)) ** 2 / 2)
            v_crit, gaps = vj, (D, min(H, OUT_SLOT_W))
            info = dict(Re_jet=Re, v_jet=vj)
        elif cand == "C1":
            pin = g.get("pin") or circ_pin(g["d"])
            D, Hf, r0 = g["dj"], g["Hf"], g.get("r0", g["dj"])
            vj = Qc / (math.pi * D * D / 4)
            Re = p["rho"] * vj * D / p["mu"]
            Nu_s, w = co.martin_single_round(Re, p["Pr"], Hf / D, 2.5)   # stagnation zone, at Martin's r/D lower bound
            warn += w
            h_stag = Nu_s * p["k"] / D
            A_stag = math.pi * r0 ** 2
            V = (Qc / 2) / (Hf * CELL_W)
            NL = (CELL_L / 2 - r0) / g["SL"]
            hb_p, dp_pins, w, info = pin_region(pin, g["ST"], g["SL"], Hf, V, NL, p, ps["Pr"], ps["mu"])
            warn += w
            hb = (h_stag * A_stag + hb_p * (A_CELL - A_stag)) / A_CELL
            dp = (K_NOZ * p["rho"] * vj ** 2 / 2 + dp_pins
                  + K_OUT * p["rho"] * ((Qc / 2) / (OUT_SLOT_W * CELL_W)) ** 2 / 2)
            v_crit = vj
            gaps = (D,) + bank_gaps(pin, g["ST"], g["SL"])
            info.update(Re_jet=Re, v_jet=vj, h_stag=h_stag)
        elif cand == "C2":
            pin = circ_pin(g["d"])
            n_in, ws, Hf = g["n_in"], g["ws"], g["Hf"]
            Lp = CELL_L / (2 * n_in)                            # inlet-slot centre to outlet-slot centre
            q_path = Qc / (2 * n_in)
            V = q_path / (Hf * CELL_W)
            NL = Lp / g["SL"]
            hb, dp_pins, w, info = pin_region(pin, g["ST"], g["SL"], Hf, V, NL, p, ps["Pr"], ps["mu"])
            warn += w
            v_slot = (Qc / n_in) / (ws * CELL_W)
            dp = K_NOZ * p["rho"] * v_slot ** 2 / 2 + dp_pins + K_OUT * p["rho"] * v_slot ** 2 / 2
            v_crit = v_slot
            gaps = (ws,) + bank_gaps(pin, g["ST"], g["SL"])
            info.update(v_slot=v_slot, Lp=Lp)
        else:
            raise ValueError(cand)
        A_eff = plate_eff_area(hb, A_fp, t_base)
        Rconv = A_DIE / (hb * A_eff) * 1e6                    # mm^2K/W
        R_die = Rc + Rconv
        T_base = T_ref + b["Q_die"] * Rconv * 1e-6 / A_DIE
        # Pr_s, mu_w at the area-mean wetted-surface temperature: pin surfaces run cooler than the base (fin efficiency)
        Ts_new = T_ref + info.get("eta_o", 1.0) * (T_base - T_ref)
        if abs(Ts_new - Ts_guess) < 0.2:
            break
        Ts_guess = Ts_new
    Tj = [Td + b["Q_die"] * R_die * 1e-6 / A_DIE for Td in T_dies]
    Tjmax = max(Tj)
    R_brief = (Tjmax - b["T_in"]) * A_DIE / b["Q_die"] * 1e6
    W = dp * Qmod
    ok = dict(dp=dp <= b["dp_cap"], flow=Qmod <= b["Qmod_cap"] * 1.0001, vel=v_crit <= b["v_max"],
              gap=min(gaps) >= b["gap_min"] - 1e-9)
    return dict(cand=cand, g=g, Qmod_lpm=Qmod / LPM, dp=dp, W=W, Rcond=Rc, Rconv=Rconv, R_brief=R_brief,
                Tjmax=Tjmax, dT_dies=max(Tj) - min(Tj), hb=hb, A_eff=A_eff, v_crit=v_crit, min_gap=min(gaps),
                ok=ok, feasible=all(ok.values()), warn=sorted(set(warn)), info=info)


# ------------------------------------------------------------------ D: two-phase in an A-type pin channel
# Fluid: R245fa (CoolProp has full EOS + transport for it). R1233zd(E), its low-GWP replacement, lacks viscosity and
# surface-tension models in CoolProp 8; it has similar properties but a lower Psat (4.49 vs 5.32 bar at 65 C).
def evaluate_D(g, b, Rc, A_fp, t_base, fluid="R245fa", Tsat=65.0, transport=None):
    """transport: optional dict(mu_l, mu_v, sigma) for fluids whose transport models CoolProp lacks (e.g. R1336mzz(Z))."""
    import CoolProp.CoolProp as CP
    T = Tsat + 273.15
    rl, rv = CP.PropsSI("D", "T", T, "Q", 0, fluid), CP.PropsSI("D", "T", T, "Q", 1, fluid)
    hfg = CP.PropsSI("H", "T", T, "Q", 1, fluid) - CP.PropsSI("H", "T", T, "Q", 0, fluid)
    if transport:
        mul, muv, sig = transport["mu_l"], transport["mu_v"], transport["sigma"]
    else:
        mul, muv = CP.PropsSI("V", "T", T, "Q", 0, fluid), CP.PropsSI("V", "T", T, "Q", 1, fluid)
        sig = CP.PropsSI("I", "T", T, "Q", 0, fluid)
    Psat, Pc, M = CP.PropsSI("P", "T", T, "Q", 0, fluid), CP.PropsSI("Pcrit", fluid), CP.PropsSI("M", fluid) * 1e3
    pin = circ_pin(g["d"])
    x_out = g["x_out"]
    mdot = N_DIE * b["Q_die"] / (x_out * hfg)                   # whole module, saturated-liquid inlet
    Qmod = mdot / rl
    n_area = 1.0 / (g["ST"] * g["SL"])
    area_ratio = (1 - n_area * pin["Ac"]) + n_area * pin["P"] * g["Hf"]   # wetted / base (eta ~ 1 first guess)
    q_wet = b["Q_die"] / (A_fp * area_ratio)
    for _ in range(30):
        h = co.cooper(Psat / Pc, M, q_wet)
        eta = co.fin_eff(h, pin["P"], pin["Ac"], K_CU, g["Hf"])
        hb = h * ((1 - n_area * pin["Ac"]) + eta * n_area * pin["P"] * g["Hf"])
        A_eff = plate_eff_area(hb, A_fp, t_base)
        q_new = b["Q_die"] / (A_eff * hb / h)                   # heat flux on wetted area
        if abs(q_new - q_wet) / q_wet < 1e-4:
            break
        q_wet = q_new
    q_chf = co.zuber_chf(hfg, rl, rv, sig)
    Rconv = A_DIE / (hb * A_eff) * 1e6
    R = Rc + Rconv
    # homogeneous two-phase dp at mean quality + acceleration
    xm = x_out / 2
    rho_m = 1 / (xm / rv + (1 - xm) / rl)
    mu_m = 1 / (xm / muv + (1 - xm) / mul)
    V = (Qmod * rl / rho_m) / (g["Hf"] * 34e-3)
    vmax = co.staggered_vmax(V, pin["w"], g["ST"], g["SL"])
    dp = co.gaddis_gnielinski_dp(vmax, pin["Dh"], g["ST"], g["SL"], 30e-3 / g["SL"], rho_m, mu_m, mu_m)
    G = mdot / (g["Hf"] * 34e-3 * (g["ST"] - pin["w"]) / g["ST"])
    dp += G ** 2 * ((x_out / rv + (1 - x_out) / rl) - 1 / rl)      # acceleration: G^2 (v_out - v_in)
    Tjmax = Tsat + b["Q_die"] * R * 1e-6 / A_DIE
    gaps = bank_gaps(pin, g["ST"], g["SL"])
    ok = dict(dp=dp <= b["dp_cap"], chf=q_wet <= q_chf, gap=min(gaps) >= b["gap_min"] - 1e-9,
              pressure=Psat - 101325 <= 25 * 6894.76)
    return dict(cand="D", g=g, Qmod_lpm=Qmod / LPM, dp=dp, W=dp * Qmod, Rcond=Rc, Rconv=Rconv,
                R_brief=(Tjmax - Tsat) * A_DIE / b["Q_die"] * 1e6, Tjmax=Tjmax, dT_dies=0.0, hb=hb, A_eff=A_eff,
                v_crit=V, min_gap=min(gaps), ok=ok, feasible=all(ok.values()),
                warn=["D: Cooper nucleate-boiling h, Zuber pool CHF (conservative), homogeneous dp"],
                info=dict(h_tp=h, q_wet=q_wet, q_chf=q_chf, chf_margin=q_chf / q_wet, Psat_bar=Psat / 1e5,
                          hfg=hfg, x_out=x_out))


# ------------------------------------------------------------------ flow solve at equal pumping power
def at_pumping_power(cand, g, W_ref, basis=BASIS, **kw):
    """Module flow such that heat-sink pumping power = W_ref (capped at the DOE flow limit)."""
    if cand == "D":
        return evaluate(cand, g, 0.0, basis, **kw)
    lo, hi = 0.01 * LPM, basis["Qmod_cap"]
    if evaluate(cand, g, hi, basis, **kw)["W"] <= W_ref:
        r = evaluate(cand, g, hi, basis, **kw)
        r["flow_capped"] = True
        return r
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if evaluate(cand, g, mid, basis, **kw)["W"] > W_ref:
            hi = mid
        else:
            lo = mid
        if hi / lo < 1.0005:
            break
    r = evaluate(cand, g, lo, basis, **kw)
    r["flow_capped"] = False
    return r


# ------------------------------------------------------------------ validation cases
def validate_osman():
    """Osman et al. 2024, SS DBC-embedded, WEG 65 C, 10 L/min inverter (3.33 L/min/module), 2.38 mm jets,
    elliptical pins D_h = 1 mm, a/b = 3, H_f = 4 mm, S_L = 1.58 mm, S_D = 2.17 mm -> S_T = 2*sqrt(S_D^2 - S_L^2).
    Published (CFD, validated by unit-cell experiments): R''_th,j-f = 11.8 mm^2K/W. Fin-free radius r0 = d_jet (assumed)."""
    basis = dict(BASIS, fluid="WEG", T_in=65.0)
    SL, SD = 1.58e-3, 2.17e-3
    g = dict(dj=2.38e-3, Hf=4e-3, SL=SL, ST=2 * math.sqrt(SD ** 2 - SL ** 2), pin=ellip_pin(1e-3, 3.0), r0=2.38e-3)
    r = evaluate("C1", g, 10 / 3 * LPM, basis)
    return dict(case="Osman 2024 SS (WEG, C1-type)", published=11.8, model=r["R_brief"], res=r)


def validate_moreno(Q_total_lpm=4.0, t_s=2e-3, footprint=10e-3, T_in=70.0):
    """Moreno & Narumanchi: ceramic-free SiC module, slot jets into plate fins (0.2 mm thick, 4 mm tall, 0.43 mm gaps),
    AmpCool AC-110 at 70 C, 12 devices. Published: h_eff ~ 17,300 W/m^2K at 4 L/min (predicted); R''_j-f = 17.4 mm^2K/W
    at 6 L/min (validated model). Geometry confirmed by Moreno et al. 2022 TPEL (refs/Moreno_2022_TPEL_...): 10 x 10 mm
    fins per device, one central 1.75 mm slot (flow path = footprint/2), 2 mm Cu, die 0.18 mm, die bond 50 um sintered
    Ag (k = 247 as in stack.py; solder k = 50 before 11-09). TPEL's own inverter model: 21.2 mm^2K/W at 4.1 L/min."""
    p = fluids.props("AC-110", T_in)
    t, s, H = 0.2e-3, 0.43e-3, 4e-3
    q_dev = Q_total_lpm * LPM / 12
    n_ch = footprint / (t + s)
    u = (q_dev / 2) / (n_ch * s * H)
    Dh = 2 * s
    Re = u * Dh / p["nu"]
    Nu = co.stephan_parallel_plates(Re, p["Pr"], footprint / 2, Dh)
    h = Nu * p["k"] / Dh
    eta = co.fin_eff(h, 2.0, t, K_CU, H)                       # per unit fin length: P = 2, Ac = t
    hb = h * (s + 2 * H * eta) / (s + t)
    layers = [stack.DBC_STACK[0], ("Ag sinter", 0.05e-3, 247.0, "Moreno 2022 TPEL"), ("Cu spreader", t_s, K_CU, "Moreno 2022 TPEL")]
    Rc, A_fp = conduction(layers)
    A_eff = min(A_fp, footprint ** 2)
    if footprint ** 2 > A_fp:                                   # plate-fin spreading beyond the footprint
        L = (footprint - math.sqrt(A_fp)) / 2
        m = math.sqrt(hb / (K_CU * t_s))
        A_eff = A_fp + math.tanh(m * L) / (m * L) * (footprint ** 2 - A_fp)
    Rconv = A_DIE / (hb * A_eff) * 1e6
    return dict(case=f"Moreno (AC-110, {Q_total_lpm:g} L/min)", h_eff=hb, Re_ch=Re, R=Rc + Rconv, Rc=Rc, Rconv=Rconv)


if __name__ == "__main__":
    v = validate_osman()
    r = v["res"]
    print(f"Osman: model R''j-f = {v['model']:.2f} vs published {v['published']} mm2K/W "
          f"({100 * (v['model'] / v['published'] - 1):+.0f}%), Rcond {r['Rcond']:.2f}, Rconv {r['Rconv']:.2f}, "
          f"dp {r['dp']:.0f} Pa, Re_jet {r['info']['Re_jet']:.0f}, v_jet {r['info']['v_jet']:.2f}, warn {r['warn']}")
    for Q in (4.0, 6.0):
        m = validate_moreno(Q)
        print(f"Moreno {Q} L/min: h_eff {m['h_eff']:.0f} W/m2K, R'' {m['R']:.1f} (Rc {m['Rc']:.2f}, Rconv {m['Rconv']:.2f}), Re_ch {m['Re_ch']:.0f}")
