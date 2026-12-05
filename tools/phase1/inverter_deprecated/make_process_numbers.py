"""Numbers for the process record report/phase1/inverter_deprecated/process.tex (every intermediate value of the calculation chain).

Nothing in calc/ is changed. The script re-traces model.evaluate step by step for the worked examples, asserts that each
trace reproduces model.evaluate (or the stored results/*.json) exactly, and writes the values as LaTeX macros
\\pc<Name> to report/phase1/inverter_deprecated/tables/process_macros.tex. Values that the calc scripts already stored are read from
results/*.json, so the process record shows the same numbers as the report.
Run (about 3 min, the finest FD grid dominates): .venv/bin/python tools/phase1/inverter_deprecated/make_process_numbers.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import correlations as co    # noqa: E402
import fd_conduction as FD   # noqa: E402
import fluids                # noqa: E402
import model as M            # noqa: E402
import stack                 # noqa: E402

J = lambda n: json.load(open(projpaths.res(n + ".json")))
MAC = {}
mm, LPM = 1e-3, M.LPM


def put(name, v, nd=2):
    assert name.isalpha(), name
    MAC[name] = v if isinstance(v, str) else f"{v:,.{nd}f}".replace(",", "\\,")


# ------------------------------------------------------------------ 1. fluid properties
f = lambda nu: math.log10(math.log10(nu + 0.7))
B_w = (f(8.11) - f(2.22)) / (math.log10(373.15) - math.log10(313.15))
A_w = f(8.11) + B_w * math.log10(313.15)
put("WaltherA", A_w, 4)
put("WaltherB", B_w, 4)
put("NuZero", fluids._nu_ac110(0.0), 1)
put("NuZeroErr", 100 * (fluids._nu_ac110(0.0) / 41.10 - 1), 1)
for T, tag in ((65.0, "Six"), (70.0, "Sev"), (40.0, "Four"), (85.0, "Eig")):
    p = fluids.ac110(T)
    put(f"rho{tag}", p["rho"], 1)
    put(f"k{tag}", p["k"], 4)
    put(f"cp{tag}", p["cp"], 0)
    put(f"mu{tag}", p["mu"] * 1e3, 3)
    put(f"nu{tag}", p["nu"] * 1e6, 3)
    put(f"Pr{tag}", p["Pr"], 1)
w = fluids.weg()
put("wegPr", w["Pr"], 2)
put("wegNu", w["nu"] * 1e6, 3)

# ------------------------------------------------------------------ 2. conduction stack, layer by layer
names = ["Die", "Sint", "CuT", "SiN", "CuB"]
for spreading, tag in ((False, "One"), (True, "Sp")):
    rows, (ax, ay) = stack.stack_resistance(stack.DBC_STACK, spreading)
    for (nm, r), key in zip(rows, names):
        put(f"st{key}{tag}", r, 2)
    put(f"stTot{tag}", sum(r for _, r in rows), 2)
# side lengths at the bottom of each layer (45 deg, capped at the stack.py cell 7.54 x 16 mm)
ax = ay = stack.DIE
for (nm, t, k, _), key in zip(stack.DBC_STACK, names):
    ax, ay = min(ax + 2 * t, stack.CELL[0]), min(ay + 2 * t, stack.CELL[1])
    put(f"stX{key}", ax * 1e3, 2)
    put(f"stY{key}", ay * 1e3, 2)
Rc_dbc, Afp_dbc = M.conduction(stack.DBC_STACK)
put("Afp", Afp_dbc * 1e6, 1)
put("stCellA", stack.CELL[0] * stack.CELL[1] * 1e6, 1)
put("mCellA", M.A_CELL * 1e6, 1)
for ts in (1, 2, 3, 6):
    rc, afp = M.conduction(stack.ceramic_free_stack(ts * mm))
    put(f"stCF{'abcdefg'[ts]}", rc, 2)
    put(f"AfpCF{'abcdefg'[ts]}", afp * 1e6, 1)
# closed-form check of the uncapped die layer
put("stDieClosed", 0.18e-3 / (300 * 5e-3 * 5.36e-3) * 25e-6 * 1e6, 3)


# ------------------------------------------------------------------ 3. trace of model.evaluate for A, B, C1, C2
def trace(cand, g, Qmod, basis=M.BASIS, layers=None, t_base=0.8e-3):
    """Line-by-line copy of model.evaluate (single phase) that keeps every intermediate value."""
    b = basis
    layers = layers or stack.DBC_STACK
    Rc, A_fp = M.conduction(layers)
    Qc = Qmod / M.N_DIE
    Ts_guess = b["T_in"] + 25.0
    hist = []
    for it in range(3):
        t = dict(it=it + 1, Ts_guess=Ts_guess)
        p0 = fluids.props(b["fluid"], b["T_in"])
        dT_cell = b["Q_die"] / (Qc * p0["rho"] * p0["cp"])
        if cand == "A":
            dT_lane = b["Q_die"] / ((Qmod / 3) * p0["rho"] * p0["cp"])
            T_ref = b["T_in"] + 1.5 * dT_lane
            T_dies = [b["T_in"] + 0.5 * dT_lane] * 3 + [T_ref] * 3
            t["dT_lane"] = dT_lane
        else:
            T_ref = b["T_in"] + 0.5 * dT_cell
            T_dies = [T_ref] * M.N_DIE
        t.update(dT_cell=dT_cell, T_ref=T_ref)
        p = fluids.props(b["fluid"], T_ref)
        ps = fluids.props(b["fluid"], Ts_guess)
        t.update(p=p, ps=ps)
        if cand == "A":
            pin = M.circ_pin(g["d"])
            V = Qmod / (g["Hf"] * 34e-3)
            NL = 30e-3 / g["SL"]
            SD = math.hypot(g["SL"], g["ST"] / 2)
            vmax = co.staggered_vmax(V, pin["w"], g["ST"], g["SL"])
            Re = p["rho"] * vmax * pin["Dh"] / p["mu"]
            Nu, _ = co.zukauskas_staggered(Re, p["Pr"], ps["Pr"], g["ST"], g["SL"], NL)
            hb, dp_pins, _, info = M.pin_region(pin, g["ST"], g["SL"], g["Hf"], V, NL, p, ps["Pr"], ps["mu"])
            dp_in = 1.5 * p["rho"] * V ** 2 / 2
            dp = dp_pins + dp_in
            mfin = math.sqrt(info["h"] * pin["P"] / (M.K_CU * pin["Ac"]))
            t.update(V=V, NL=NL, SD=SD, diag=SD < (g["ST"] + pin["w"]) / 2, vmax=vmax, Re=Re, Nu=Nu, C2=co._row_correction(NL),
                     dp_pins=dp_pins, dp_in=dp_in, mfin=mfin, mH=mfin * g["Hf"], n=1 / (g["ST"] * g["SL"]), pin=pin)
        elif cand == "B":
            D, H = g["dj"], g["H"]
            vj = Qc / (math.pi * D * D / 4)
            Re = p["rho"] * vj * D / p["mu"]
            r_eq = math.sqrt(M.A_CELL / math.pi)
            Nu, _ = co.martin_single_round(Re, p["Pr"], H / D, r_eq / D)
            hb = Nu * p["k"] / D
            u = (Qc / 2) / (H * M.CELL_W)
            dpn = M.K_NOZ * p["rho"] * vj ** 2 / 2
            dpf = 12 * p["mu"] * (M.CELL_L / 2) * u / H ** 2
            dpo = M.K_OUT * p["rho"] * ((Qc / 2) / (M.OUT_SLOT_W * M.CELL_W)) ** 2 / 2
            dp = dpn + dpf + dpo
            info = {}
            t.update(vj=vj, Re=Re, r_eq=r_eq, rD=r_eq / D, HD=H / D, Nu=Nu, u=u, dpn=dpn, dpf=dpf, dpo=dpo)
        elif cand == "C1":
            pin = g.get("pin") or M.circ_pin(g["d"])
            D, Hf, r0 = g["dj"], g["Hf"], g.get("r0", g["dj"])
            vj = Qc / (math.pi * D * D / 4)
            Re = p["rho"] * vj * D / p["mu"]
            Nu_s, _ = co.martin_single_round(Re, p["Pr"], Hf / D, 2.5)
            h_stag = Nu_s * p["k"] / D
            A_stag = math.pi * r0 ** 2
            V = (Qc / 2) / (Hf * M.CELL_W)
            NL = (M.CELL_L / 2 - r0) / g["SL"]
            hb_p, dp_pins, _, info = M.pin_region(pin, g["ST"], g["SL"], Hf, V, NL, p, ps["Pr"], ps["mu"])
            hb = (h_stag * A_stag + hb_p * (M.A_CELL - A_stag)) / M.A_CELL
            dpn = M.K_NOZ * p["rho"] * vj ** 2 / 2
            dpo = M.K_OUT * p["rho"] * ((Qc / 2) / (M.OUT_SLOT_W * M.CELL_W)) ** 2 / 2
            dp = dpn + dp_pins + dpo
            t.update(vj=vj, Re=Re, HD=Hf / D, h_stag=h_stag, A_stag=A_stag, V=V, NL=NL, hb_p=hb_p, dpn=dpn,
                     dp_pins=dp_pins, dpo=dpo, C2=co._row_correction(max(NL, 1)))
        elif cand == "C2":
            pin = M.circ_pin(g["d"])
            n_in, ws, Hf = g["n_in"], g["ws"], g["Hf"]
            Lp = M.CELL_L / (2 * n_in)
            q_path = Qc / (2 * n_in)
            V = q_path / (Hf * M.CELL_W)
            NL = Lp / g["SL"]
            hb, dp_pins, _, info = M.pin_region(pin, g["ST"], g["SL"], Hf, V, NL, p, ps["Pr"], ps["mu"])
            v_slot = (Qc / n_in) / (ws * M.CELL_W)
            dpn = M.K_NOZ * p["rho"] * v_slot ** 2 / 2
            dpo = M.K_OUT * p["rho"] * v_slot ** 2 / 2
            dp = dpn + dp_pins + dpo
            t.update(Lp=Lp, V=V, NL=NL, v_slot=v_slot, dpn=dpn, dp_pins=dp_pins, dpo=dpo, C2=co._row_correction(max(NL, 1)))
        A_eff = M.plate_eff_area(hb, A_fp, t_base)
        Lpl = max((math.sqrt(M.A_CELL) - math.sqrt(A_fp)) / 2, 1e-9)
        mpl = math.sqrt(hb / (M.K_CU * t_base))
        Rconv = M.A_DIE / (hb * A_eff) * 1e6
        R_die = Rc + Rconv
        T_base = T_ref + b["Q_die"] * Rconv * 1e-6 / M.A_DIE
        Ts_new = T_ref + info.get("eta_o", 1.0) * (T_base - T_ref)
        t.update(hb=hb, info=info, dp=dp, A_eff=A_eff, Lpl=Lpl, mpl=mpl, etapl=math.tanh(mpl * Lpl) / (mpl * Lpl),
                 Rc=Rc, A_fp=A_fp, Rconv=Rconv, R_die=R_die, T_base=T_base, Ts_new=Ts_new, T_dies=T_dies)
        hist.append(t)
        if abs(Ts_new - Ts_guess) < 0.2:
            break
        Ts_guess = Ts_new
    Tj = [Td + b["Q_die"] * R_die * 1e-6 / M.A_DIE for Td in T_dies]
    t["Tj"] = max(Tj)
    t["fluidK"] = max(Tj) - b["T_in"] - b["Q_die"] * R_die * 1e-6 / M.A_DIE
    t["R_brief"] = (max(Tj) - b["T_in"]) * M.A_DIE / b["Q_die"] * 1e6
    ref = M.evaluate(cand, g, Qmod, basis, stack_layers=layers, t_base=t_base)
    assert abs(ref["Tjmax"] - t["Tj"]) < 1e-9 and abs(ref["hb"] - t["hb"]) < 1e-6, (cand, ref["Tjmax"], t["Tj"])
    return t, hist


P1 = J("phase1")
G = {c: {k: (v if k in ("n_in", "x_out") else v * 1e-3) for k, v in P1["best"][c]["g_mm"].items()} for c in P1["best"]}
Qcap = M.BASIS["Qmod_cap"]

tA, hA = trace("A", G["A"], Qcap)
pin = tA["pin"]
put("Aiter", str(len(hA)))
put("ATsOne", hA[0]["Ts_guess"], 1)
put("ATsTwo", hA[1]["Ts_guess"], 2) if len(hA) > 1 else None
put("ATsThr", hA[2]["Ts_guess"], 2) if len(hA) > 2 else None
put("ATsLast", tA["Ts_new"], 2)
put("ATsRes", abs(tA["Ts_new"] - tA["Ts_guess"]), 3)
put("AdTlane", tA["dT_lane"], 3)
put("ATref", tA["T_ref"], 2)
put("ArhoR", tA["p"]["rho"], 1)
put("AmuR", tA["p"]["mu"] * 1e3, 3)
put("AkR", tA["p"]["k"], 4)
put("AcpR", tA["p"]["cp"], 0)
put("APrR", tA["p"]["Pr"], 2)
put("APrS", tA["ps"]["Pr"], 2)
put("AmuS", tA["ps"]["mu"] * 1e3, 3)
put("AwallF", (tA["p"]["Pr"] / tA["ps"]["Pr"]) ** 0.25, 3)
put("AV", tA["V"], 4)
put("ASD", tA["SD"] * 1e3, 4)
put("ASDcrit", (G["A"]["ST"] + G["A"]["d"]) / 2 * 1e3, 4)
put("Avmax", tA["vmax"], 4)
put("ARe", tA["Re"], 1)
put("ANL", tA["NL"], 2)
put("AC", tA["C2"], 3)
put("ANu", tA["Nu"], 3)
put("Ah", tA["info"]["h"], 0)
put("AP", pin["P"] * 1e3, 4)
put("AAc", pin["Ac"] * 1e6, 4)
put("Am", tA["mfin"], 1)
put("AmH", tA["mH"], 3)
put("Aeta", tA["info"]["eta"], 3)
put("An", tA["n"] * 1e-6, 4)
put("Abare", 1 - tA["n"] * pin["Ac"], 4)
put("Afin", tA["n"] * pin["P"] * G["A"]["Hf"], 3)
put("Awet", 1 - tA["n"] * pin["Ac"] + tA["n"] * pin["P"] * G["A"]["Hf"], 3)
put("Ahb", tA["hb"], 0)
put("Aetao", tA["info"]["eta_o"], 3)
put("ALpl", tA["Lpl"] * 1e3, 3)
put("Ampl", tA["mpl"], 1)
put("Aetapl", tA["etapl"], 3)
put("AAeff", tA["A_eff"] * 1e6, 1)
put("ARconv", tA["Rconv"], 2)
put("ARc", tA["Rc"], 2)
put("ARdie", tA["R_die"], 2)
put("ATbase", tA["T_base"], 2)
put("ADTdie", 113 * tA["R_die"] * 1e-6 / M.A_DIE, 2)
put("AfluidK", tA["fluidK"], 2)
put("ATj", tA["Tj"], 2)
put("ARbrief", tA["R_brief"], 2)
put("Adppins", tA["dp_pins"], 0)
put("Adpin", tA["dp_in"], 0)
put("Adp", tA["dp"], 0)
put("AW", tA["dp"] * Qcap, 3)
put("AWinv", 3 * tA["dp"] * Qcap, 3)
put("AlumpConvOneD", 1e6 / tA["hb"], 1)

# B, C1, C2: one trace each at the cap flow (all candidates run at the cap, see the W check below)
tB, _ = trace("B", G["B"], Qcap)
for k, v, nd in (("vj", tB["vj"], 3), ("Re", tB["Re"], 0), ("req", tB["r_eq"] * 1e3, 2), ("rD", tB["rD"], 2),
                 ("HD", tB["HD"], 2), ("Nu", tB["Nu"], 2), ("hb", tB["hb"], 0), ("dpn", tB["dpn"], 0), ("dpf", tB["dpf"], 1),
                 ("dpo", tB["dpo"], 0), ("dp", tB["dp"], 0), ("Rconv", tB["Rconv"], 2), ("Tj", tB["Tj"], 1),
                 ("AAeff", tB["A_eff"] * 1e6, 1), ("fluidK", tB["fluidK"], 2)):
    put("B" + k, v, nd)
tC, _ = trace("C1", G["C1"], Qcap)
for k, v, nd in (("vj", tC["vj"], 3), ("Re", tC["Re"], 0), ("HD", tC["HD"], 2), ("hstag", tC["h_stag"], 0),
                 ("Astag", tC["A_stag"] * 1e6, 2), ("V", tC["V"], 4), ("NL", tC["NL"], 2), ("C", tC["C2"], 3),
                 ("hbp", tC["hb_p"], 0), ("hb", tC["hb"], 0), ("h", tC["info"]["h"], 0), ("Repin", tC["info"]["Re_pin"], 1),
                 ("dp", tC["dp"], 0), ("dpn", tC["dpn"], 0), ("dppins", tC["dp_pins"], 0), ("dpo", tC["dpo"], 0),
                 ("Rconv", tC["Rconv"], 2), ("Tj", tC["Tj"], 1)):
    put("Ci" + k, v, nd)
tD2, _ = trace("C2", G["C2"], Qcap)
for k, v, nd in (("Lp", tD2["Lp"] * 1e3, 2), ("V", tD2["V"], 4), ("NL", tD2["NL"], 2), ("C", tD2["C2"], 3),
                 ("h", tD2["info"]["h"], 0), ("Repin", tD2["info"]["Re_pin"], 1), ("hb", tD2["hb"], 0),
                 ("vslot", tD2["v_slot"], 3), ("dp", tD2["dp"], 0), ("dpn", tD2["dpn"], 0), ("dppins", tD2["dp_pins"], 0),
                 ("dpo", tD2["dpo"], 0), ("Rconv", tD2["Rconv"], 2), ("Tj", tD2["Tj"], 1)):
    put("Cii" + k, v, nd)

# hydraulic power at the cap of each best design: all below W_ref = 0.25 W -> the flow cap binds
for c, tag in (("A", "A"), ("B", "B"), ("C1", "Ci"), ("C2", "Cii")):
    put(f"Wcap{tag}", P1["best"][c]["W"], 3)
    put(f"dpcap{tag}", P1["best"][c]["dp"] / 1e3, 2)

# ------------------------------------------------------------------ D (R245fa) worked numbers
d = P1["best"]["D"]
rD = M.evaluate("D", G["D"], 0.0)
put("Dhtp", rD["info"]["h_tp"], 0)
put("Dqwet", rD["info"]["q_wet"] / 1e4, 1)
put("Dqchf", rD["info"]["q_chf"] / 1e4, 1)
put("Dchf", rD["info"]["chf_margin"], 2)
put("Dpsat", rD["info"]["Psat_bar"], 2)
put("Dhfg", rD["info"]["hfg"] / 1e3, 1)
put("Dhb", rD["hb"], 0)
put("DQ", rD["Qmod_lpm"], 3)
put("Ddp", rD["dp"] / 1e3, 2)
put("DTj", rD["Tjmax"], 1)

# ------------------------------------------------------------------ 4. validation cases, traced
v = M.validate_osman()
r = v["res"]
put("OsR", v["model"], 2)
put("OsErr", 100 * (v["model"] / 11.8 - 1), 0)
put("OsRc", r["Rcond"], 2)
put("OsRconv", r["Rconv"], 2)
put("OsHb", r["hb"], 0)
put("OsH", r["info"]["h"], 0)
put("OsHstag", r["info"]["h_stag"], 0)
put("OsEta", r["info"]["eta"], 3)
put("OsRepin", r["info"]["Re_pin"], 0)
put("OsRejet", r["info"]["Re_jet"], 0)
put("OsVjet", r["info"]["v_jet"], 2)
put("OsDp", r["dp"], 0)
put("OsAeff", r["A_eff"] * 1e6, 1)
pe = M.ellip_pin(1e-3, 3.0)
put("OsEa", pe["a"] * 1e3, 3)
put("OsEb", pe["b"] * 1e3, 3)
put("OsST", 2 * math.sqrt(2.17 ** 2 - 1.58 ** 2), 3)
put("OsHD", 4 / 2.38, 2)
put("OsNL", (M.CELL_L / 2 - 2.38e-3) / 1.58e-3, 2)
fl_os = r["Tjmax"] - 65 - 113 * (r["Rcond"] + r["Rconv"]) * 1e-6 / M.A_DIE
s_os = FD.solve(r["hb"], 0.5, 4)
R_os_fd = s_os["R_fd"] + fl_os * M.A_DIE / 113 * 1e6
put("OsFluidR", fl_os * M.A_DIE / 113 * 1e6, 2)
put("OsRfd", s_os["R_fd"], 2)
put("OsRfdBrief", R_os_fd, 2)
put("OsFdErr", 100 * (R_os_fd / 11.8 - 1), 0)
lo, hi = 1e4, 1e6                      # h_b at which the FD chain would reproduce Osman's 11.8 (bisection)
for _ in range(25):
    mid = math.sqrt(lo * hi)
    lo, hi = (mid, hi) if FD.solve(mid, 0.5, 4)["R_fd"] > 11.8 - fl_os * M.A_DIE / 113 * 1e6 else (lo, mid)
put("OsNeedHb", hi, 0)
put("OsNeedRat", hi / r["hb"], 2)
put("OsCondFD", FD.solve(1e9, 0.5, 4)["R_fd"], 2)
for Q, tag in ((4.0, "Four"), (6.0, "Six"), (4.1, "Tpel")):
    m = M.validate_moreno(Q)
    put(f"Mo{tag}hb", m["h_eff"], 0)
    put(f"Mo{tag}R", m["R"], 2)
    put(f"Mo{tag}Rc", m["Rc"], 2)
    put(f"Mo{tag}Rconv", m["Rconv"], 2)
    put(f"Mo{tag}Re", m["Re_ch"], 1)
pm = fluids.props("AC-110", 70.0)
q_dev = 6.0 * LPM / 12
n_ch = 10e-3 / (0.2e-3 + 0.43e-3)
u = (q_dev / 2) / (n_ch * 0.43e-3 * 4e-3)
put("MoNch", n_ch, 2)
put("MoU", u, 4)
put("MoX", 5e-3 / (0.86e-3 * (u * 0.86e-3 / pm["nu"]) * pm["Pr"]), 4)
Nu6 = co.stephan_parallel_plates(u * 0.86e-3 / pm["nu"], pm["Pr"], 5e-3, 0.86e-3)
put("MoNu", Nu6, 2)
put("Moh", Nu6 * pm["k"] / 0.86e-3, 0)
put("MoEta", co.fin_eff(Nu6 * pm["k"] / 0.86e-3, 2.0, 0.2e-3, M.K_CU, 4e-3), 3)
put("MoFourErr", 100 * (M.validate_moreno(4.0)["h_eff"] / 17300 - 1), 0)
put("MoSixErr", 100 * (M.validate_moreno(6.0)["R"] / 17.4 - 1), 0)
put("MoTpelErr", 100 * (M.validate_moreno(4.1)["R"] / 21.2 - 1), 0)

# ------------------------------------------------------------------ 5. 3-D FD: grid check and split of the FD resistance
for dxy, nz, tag in ((0.5, 4, "a"), (0.25, 6, "b"), (0.125, 10, "c")):
    s = FD.solve(tA["hb"], dxy, nz)
    put(f"fdR{tag}", s["R_fd"], 2)
    put(f"fdRmin{tag}", s["R_fd_min"], 2)
    put(f"fdN{tag}", f"{s['n']:,}".replace(",", "\\,"))
    put(f"fdE{tag}", 100 * s["energy_err"], 4)
s_inf = FD.solve(1e8, 0.5, 4)
s_cf_inf = FD.solve(1e8, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
s_cf = FD.solve(tA["hb"], 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
put("fdCond", s_inf["R_fd"], 2)
put("fdConv", FD.solve(tA["hb"], 0.5, 4)["R_fd"] - s_inf["R_fd"], 2)
put("fdCFCond", s_cf_inf["R_fd"], 2)
put("fdCF", s_cf["R_fd"], 2)
put("fdCFConv", s_cf["R_fd"] - s_cf_inf["R_fd"], 2)
rc3, afp3 = M.conduction(stack.ceramic_free_stack(3e-3))
put("lumpCFConv", M.A_DIE / (tA["hb"] * M.plate_eff_area(tA["hb"], afp3, 3e-3)) * 1e6, 2)
put("lumpCFAeff", M.plate_eff_area(tA["hb"], afp3, 3e-3) * 1e6, 1)
FDJ = J("phase1_fd")
put("fdRatioA", FDJ["A"]["R_fd"] / FDJ["A"]["R_lumped"], 3)
for c, tag in (("A", "A"), ("B", "B"), ("C1", "Ci"), ("C2", "Cii"), ("D", "D")):
    put(f"fdTj{tag}", FDJ[c]["Tj_fd"], 1)
    put(f"lumpTj{tag}", FDJ[c]["Tj_lumped"], 1)
    put(f"fdRat{tag}", FDJ[c]["R_fd"] / FDJ[c]["R_lumped"], 2)
    put(f"fdSpread{tag}", FDJ[c]["dT_dies_fd"], 1)
for row in FDJ["A_ceramic_free"]:
    put(f"cfTj{'abcde'[int(row['t_s'])]}", row["Tj_fd"], 1)
pr1 = J("pr1_checks")
put("crowdDBC", pr1["spread"]["DBC"]["conduction_K"], 2)
put("crowdCF", pr1["spread"]["CF3"]["conduction_K"], 2)
put("coolSpread", pr1["spread"]["DBC"]["coolant_K"], 2)
put("wegTj", pr1["fluids"]["WEG"]["Tj_fd_dbc"], 1)
put("wegHb", pr1["fluids"]["WEG"]["hb"], 0)

# Zukauskas branch switch at Re_max = 100 (with the Pr factors this is the size of the jump)
put("ZkLo", 0.9 * 99.999 ** 0.4, 2)
put("ZkHi", 0.51 * 100 ** 0.5, 2)
gd1 = dict(d=1e-3, ST=2e-3, SL=2e-3 * math.sqrt(3) / 2, Hf=6e-3)
r1 = M.evaluate("A", gd1, Qcap)
put("ZkDoneRe", r1["info"]["Re_pin"], 0)
put("ZkDoneHb", r1["hb"], 0)
put("ZkDoneTj", r1["Tjmax"], 1)

# ------------------------------------------------------------------ 6. CFD checks of A (stored results)
for name, tag in (("cfd_A_pinbank_m0", "m"), ("cfd_A_pinbank_m1", "f")):
    c = J(name)
    put(f"cfdH{tag}", c["h_cfd"], 0)
    put(f"cfdHm{tag}", c["h_model"], 0)
    put(f"cfdDp{tag}", c["dp_cfd"], 0)
    put(f"cfdDpm{tag}", c["dp_model"], 0)
    put(f"cfdRe{tag}", c["Re_max"], 1)
    put(f"cfdTout{tag}", c["T_out"], 4)
ch = J("cht_check")
for k, name, nd in (("eta_o_cfd", "EtaoCfd", 3), ("eta_o_model", "EtaoMod", 3), ("eta_f_model", "EtafMod", 3),
                    ("hb_correction", "Corr", 3), ("Tj_cf3_corrected", "Tj", 1), ("h_wet_iso", "Hwet", 0)):
    put("cht" + name, ch[k], nd)
put("chtHbReal", ch["real"]["h_b"], 0)
put("chtHbIso", ch["iso"]["h_b"], 0)
put("chtEnth", 100 * ch["real"]["enthalpy_vs_wall"], 2)

# ------------------------------------------------------------------ 7. decision matrix (Phase 1, FD basis)
dec = FDJ["decision_fd"]
for c, tag in (("A", "A"), ("D", "D")):
    put(f"mTot{tag}", dec["total"][c], 2)
    for k in ("Tjmax", "uniformity", "dp"):
        put(f"mS{tag}{k.capitalize()}", dec["scores"][k][c], 2)
put("mWinA", 100 * dec["random_wins"]["A"], 0)
put("mWinD", 100 * dec["random_wins"]["D"], 0)

# ------------------------------------------------------------------ 8. final matrix (stored)
fm = J("final_matrix")
for k, tag in (("A+E", "AE"), ("E7", "Eseven"), ("M2-Z", "MZ"), ("C1+E", "CiE"), ("F-2+E", "FtwoE")):
    o = next(o for o in fm["options"] if o["key"] == k)
    put(f"fmTj{tag}", o["Tj"], 1)
    put(f"fmTot{tag}", fm["totals"][k], 2)
    put(f"fmWin{tag}", 100 * fm["win_share_random_weights"][k], 0)

# ------------------------------------------------------------------ 9. two-phase chain (stored results)
r15 = J("phase15_r1336")
ch = r15["checks"]
put("ZTsat", r15["T_sat_DOE"]["R1336mzz(Z)"], 2)
put("ZTsatRfa", r15["T_sat_DOE"]["R245fa"], 1)
put("Zmul", r15["transport_Z_at_TDOE"]["mu_l"] * 1e3, 3)
put("Zsig", r15["transport_Z_at_TDOE"]["sigma"] * 1e3, 2)
put("ZchkPsat", ch["psat_25C_MPa"] * 1e3, 2)
put("ZchkPsatB", ch["bulletin_psat_MPa"] * 1e3, 2)
put("ZchkRho", ch["rho_l_25C"], 1)
put("ZchkHfg", ch["hfg_nbp_kJ"], 1)
put("ZchkMu", ch["mu_l_fit_25C_cP"], 4)
for x in r15["rows"]:
    if x["fluid"] != "R245fa":
        tag = ("Apin" if "A pins" in x["label"] else "Reopt") + ("CF" if x["pkg"] == "CF 3 mm" else "DBC")
        put(f"Z{tag}Tj", x["Tj_fd"], 1)
        put(f"Z{tag}Chf", x["chf_margin"], 2)
        put(f"Z{tag}Htp", x["h_tp"], 0)
        put(f"Z{tag}Q", x["Qmod_lpm"], 3)
P15 = {o["key"]: o for o in J("phase15_twophase")["options"]}
for k, tag in (("A2-Z", "AZ"), ("M2-Z", "MZ"), ("A2-N", "AN"), ("M2-N", "MN")):
    o = P15[k]
    put(f"{tag}Tj", o["Tj"], 1)
    put(f"{tag}Mean", o["chf_margin_mean"], 2)
    put(f"{tag}Loc", o["chf_margin_local_min"], 2)
    put(f"{tag}X", o["x_peak_worst_die"], 3)
    put(f"{tag}Void", o["void_peak_worst_die"], 2)
    put(f"{tag}Dp", o["dp"] / 1e3, 2)
    put(f"{tag}Qpk", o["q_peak_base"] / 1e4, 1)
    put(f"{tag}Qwpk", o["q_wet_peak"] / 1e4, 1)
    put(f"{tag}Htp", o["h_tp"], 0)
    put(f"{tag}Hb", o["hb"], 0)
put("ZqZuber", P15["M2-Z"]["q_chf"] / 1e4, 1)
put("NqZuber", P15["M2-N"]["q_chf"] / 1e4, 1)
t15 = J("phase15_twophase")["totals"]
put("ptTotPone", t15["P1"], 2)
put("ptTotMZ", t15["M2-Z"], 2)
put("ptTotAZ", t15["A2-Z"], 2)
for x in J("phase15_dp")["rows"]:
    tag = x["key"].replace("-", "").replace("2", "")
    for term, v in x["terms_Pa"].items():
        put(f"dp{tag}{term.capitalize()}", v, 0)
    put(f"dp{tag}Psig", x["p_in_psig"], 2)
    put(f"dp{tag}DTsat", x["dTsat_in_out"], 2)
e2 = J("e2_hybrid_chf")
for k, nd in (("rho_f", 1), ("rho_g", 2), ("h_fg", 0), ("cp_f", 0)):
    put("Et" + k.replace("_", ""), e2[k] / (1e3 if k == "h_fg" else 1), nd)
put("Etratio", e2["rho_f"] / e2["rho_g"], 1)
put("Etwet", e2["heat_flux"]["CF3"]["wet"], 3)
put("EtqpkCF", e2["heat_flux"]["CF3"]["q_peak"] / 1e4, 1)
put("EtqpkDBC", e2["heat_flux"]["DBC"]["q_peak"] / 1e4, 1)
put("Etqmean", e2["heat_flux"]["CF3"]["q_mean"] / 1e4, 1)
put("EtTjCF", e2["heat_flux"]["CF3"]["Tj"], 1)
put("EtZuber", e2["zuber_pool"] / 1e4, 1)
e2r = [x for x in e2["rows"] if abs(x["Q_lpm"] - 10 / 3) < 1e-6 and x["dT_sub"] == 40][0]
put("EtU", e2r["U_jet"], 3)
put("EtUch", e2r["U_ch"], 4)
put("EtdTbulk", e2r["dT_bulk"], 2)
put("Etqjet", e2r["q_jet"] / 1e4, 1)
put("Etqch", e2r["q_ch"] / 1e4, 1)
put("Etqhyb", e2r["q_hybrid"] / 1e4, 1)
put("Etmwet", e2r["margin_peak_CF3_wet"], 2)
put("Etmflat", e2r["margin_peak_CF3"], 2)
put("Etljet", e2r["local_jet_wet"], 2)
put("Etlch", e2r["local_ch_wet"], 2)
e34 = J("e3_e4_slots")["variants"]
for k, tag in (("E3", "Ethr"), ("E4a", "EfourA"), ("E4b", "EfourB")):
    rr = [x for x in e34[k]["rows"] if x["dT_sub"] == 40][0]
    put(f"{tag}U", e34[k]["U"], 2)
    put(f"{tag}Dp", rr["dp"] / 1e3, 2)
    put(f"{tag}Jet", rr["jet_wet"], 2)
    put(f"{tag}Chf", rr["ch34_wet"], 2)
    put(f"{tag}Chb", rr["chband_wet"], 2)
    put(f"{tag}Ph", rr["P_hyd"], 2)
for c in J("e5_height")["cases"]:
    if c["t_s"] in (3.0, 6.0) and round(c["H"] * 1e3) in (6, 4, 3):
        rr = [x for x in c["rows"] if x["dT_sub"] == 40][0]
        tag = f"H{'xxxTFxS'[round(c['H'] * 1e3)]}t{'xxxTxxS'[int(c['t_s'])]}"
        put(f"Ef{tag}Tj", c["Tj"], 1)
        put(f"Ef{tag}Hb", c["h_b"], 0)
        put(f"Ef{tag}Qo", c["q_out"] / 1e4, 1)
        put(f"Ef{tag}Dp", rr["dp"] / 1e3, 2)
        put(f"Ef{tag}Cf", rr["ch34_wet"], 2)
        put(f"Ef{tag}Cb", rr["chb_wet"], 2)
        put(f"Ef{tag}Wet", c["wet"], 3)
e6 = [c for c in J("e6_lanes")["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 3.0][0]
put("EsixTj", e6["Tj"], 1)
put("EsixQo", e6["q_out"] / 1e4, 0)
put("EsixCh", [x for x in e6["rows"] if x["dT_sub"] == 40][0]["ch_wet"], 2)
ce = J("cfd_E3")
for H in ("H6", "H4"):
    put(f"ce{'Six' if H == 'H6' else 'Four'}pos", ce[H]["position_between_bounds"], 3)
    put(f"ce{'Six' if H == 'H6' else 'Four'}share", 100 * ce[H]["share_R_in_bands"], 0)
    put(f"ce{'Six' if H == 'H6' else 'Four'}U", ce[H]["U_band_min"], 4)
    put(f"ce{'Six' if H == 'H6' else 'Four'}Ulo", ce[H]["U_bound_34mm"], 4)
    put(f"ce{'Six' if H == 'H6' else 'Four'}Uhi", ce[H]["U_bound_band"], 4)
    put(f"ce{'Six' if H == 'H6' else 'Four'}m", [x for x in ce[H]["rows"] if x["dT_sub"] == 40][0]["margin_ch_cfd"], 2)
put("ceEseven", ce["H4_E7"], 2)
put("ceEsevenLo", ce["H4_E7_U-10%"], 2)
es = J("estimates_tbd")
put("esPosLo", es["e3"]["H6"]["open_strip"]["position"], 2)
put("esPosHi", es["e3"]["H6"]["pins_to_slot"]["position"], 2)
put("esEsevLo", es["e3"]["H4"]["open_strip"]["margin40_E7"], 2)
put("esEsevHi", es["e3"]["H4"]["pins_to_slot"]["margin40_E7"], 2)
gy = es["gyroid"]
put("esFoneHb", gy["F1"]["h_b"], 0)
put("esFoneRat", gy["F1"]["ratio_to_A_model"], 2)
put("esFoneTj", gy["F1"]["Tj"], 1)
put("esFoneDp", gy["F1"]["dp_lane"] / 1e3, 2)
put("esFtwoHb", gy["F2"]["h_b"], 0)
put("esFtwoRat", gy["F2"]["ratio_to_A_model"], 2)
put("esFtwoTj", gy["F2"]["Tj"], 1)
put("esFtwoDp", gy["F2"]["dp_lane"] / 1e3, 2)
put("esFtwoLo", gy["F2"]["h_b_range"][0], 0)
put("esFtwoHi", gy["F2"]["h_b_range"][1], 0)
put("esC", gy["sensitivity"]["m0.6_k2.0"]["C"], 3)
put("esErgun", gy["ergun_inertial_share"], 2)
tp = J("tpms_check")
for key, tag in (("phi=0.5,a=1.6mm", "a"), ("phi=0.5,a=1.8mm", "b"), ("phi=0.8,a=1.6mm", "c"), ("phi=0.8,a=1.8mm", "d")):
    put(f"tpPass{tag}", tp["passage"][key]["d_pass_mm"], 2)
k = tp["kemerli"]
put("tpdTs", k["dT_s"], 2)
put("tpdTb", k["dT_bulk_mean"], 3)
put("tpdTsp", k["dT_spreader"], 3)
put("tpHb", k["hb_equiv"], 0)
put("tpRat", k["hb_ratio_to_A"], 2)
put("tpFwK", k["flow_per_width_K"] * 1e3, 3)
put("tpFwA", k["flow_per_width_A"] * 1e3, 3)
put("tpDp", k["dp_Pa_per_10mm"], 0)
put("tpTjK", tp["whatif_A_CF3"]["gyroid, Kemerli-level"]["Tj_fd"], 1)
cf = J("cfd_F")
put("cfValH", cf["F1_val"]["h_K"], 0)
put("cfValHerr", 100 * cf["F1_val"]["h_K_vs_paper"], 1)
put("cfValDp", cf["F1_val"]["dp"], 0)
put("cfValDpRat", cf["F1_val"]["dp"] / cf["F1_val"]["dp_paper"], 2)
put("cfValEb", 100 * cf["F1_val"]["energy_balance"], 3)
for n, tag in (("F1", "One"), ("F2", "Two")):
    put(f"cf{tag}Hb", cf[n]["h_b"], 0)
    put(f"cf{tag}Rat", cf[n]["hb_ratio_to_A_cfd"], 3)
    put(f"cf{tag}HbM", cf[n]["h_b_model_basis"], 0)
    put(f"cf{tag}Tj", cf[n]["Tj_ratio_model"], 1)
    put(f"cf{tag}TjD", cf[n]["Tj_direct"], 1)
    put(f"cf{tag}TjR", cf[n]["Tj_ratio"], 1)
    put(f"cf{tag}Dp", cf[n]["dp_lane"] / 1e3, 2)
put("cfGrid", 100 * cf["grid_F2_hb_change"], 1)
fm = J("final_matrix")
put("fmBias", fm["bias_tie_shift_best_two"], 2)
put("fmFtwoAlt", fm["F2_total_at_estimated_dp"], 2)
put("fmQwinAE", 100 * fm["win_share_random_qual"]["A+E"], 0)
E7 = next(o for o in fm["options"] if o["key"] == "E7")
put("fmEsevMmean", E7["m_mean"], 2)
for kk, tag in (("Tjmax", "Tj"), ("uniformity", "Un"), ("dp", "Dp"), ("boiling", "Bo")):
    put(f"fmSAE{tag}", fm["scores"]["A+E"][kk], 2)
    put(f"fmSEseven{tag}", fm["scores"]["E7"][kk], 2)
sens = J("sens_AE_fd")["coef"]
put("snTin", sens["dTj_dTin"], 2)
put("snQ", sens["S_Q"], 2)
put("snV", sens["S_V"], 2)
put("snW", sens["S_W"], 2)
put("snH", sens["S_h"], 2)
put("snAC", sens["dTj_AC122"], 1)

# ------------------------------------------------------------------ 10. Osman measured unit cell (calc/phase1/inverter_deprecated/osman_unitcell_check.py)
ou = J("osman_unitcell_check")
for p_, tag in zip(ou["points"], ("a", "b", "c")):
    put(f"ouModel{tag}", p_["R_model"], 2)
    put(f"ouMeas{tag}", p_["R_meas"], 1)
    put(f"ouErr{tag}", 100 * (p_["ratio"] - 1), 0)
for fl, ft in (("WEG", "W"), ("AC-110", "O")):
    for c, ct in (("A", "A"), ("C1", "Ci"), ("C1-Osman", "Co")):
        put(f"ou{ft}{ct}", ou["fluids"][fl][c]["R_bf"], 2)

# ------------------------------------------------------------------ 11. Osman thesis checks (calc/phase1/inverter_deprecated/osman_thesis_check.py)
ot = J("osman_thesis_check")
rs = [x["ratio"] for x in ot["fea"]]
put("otFeaLo", 100 * (min(rs) - 1), 0)
put("otFeaHi", 100 * (max(rs) - 1), 0)
put("otFdThirtySeven", ot["fd_at_37000"], 2)
put("otHeff", ot["conv"]["h_eff_thesis"], 0)
put("otHbModel", ot["conv"]["hb_model"], 0)
put("otErr", 100 * (ot["conv"]["hb_model"] / ot["conv"]["h_eff_thesis"] - 1), 0)
put("otFac", ot["conv"]["factor"], 2)
put("otAweg", ot["A_weg_hb"], 0)
c1c = ot["options"]["C1_corrected"]
put("otCHb", c1c["hb"], 0)
put("otCTjE", c1c["Tj_E"], 1)
put("otCTjDBC", c1c["Tj_dbc"], 1)
put("otCDp", c1c["dp"] / 1e3, 2)
mc = ot["matrix_C1_corrected"]
put("otMatC", mc["totals"]["C1+E"], 2)
put("otMatA", mc["totals"]["A+E"], 2)
put("otWinC", 100 * mc["win_share"]["C1+E"], 0)
put("otWinA", 100 * mc["win_share"]["A+E"], 0)
put("otTie", ot["tie_factor"], 2)
mck, dck = ot["module_check"], ot["dp_check"]
put("otModHb", mck["hb_model"], 0)
put("otModHeq", mck["h_equiv"], 0)
put("otFacMod", mck["factor"], 1)
put("otFacModCell", mck["factor_unit_cell"], 1)
put("otDpCiRat", dck["c1_model_over_meas"], 2)
put("otDpARat", dck["A_model_over_cfd"], 2)
put("otDpAreal", dck["A_dp_cfd_level"] / 1e3, 1)
put("otDpCireal", dck["C1_dp_meas_level"] / 1e3, 1)
for x in ot["fea"]:
    if x["h"] == 19000:
        put("otFeaNineteen", x["R_fea"], 2)
        put("otFdNineteen", x["R_fd"], 2)

with open(os.path.join(ROOT, "report", "phase1", "inverter_deprecated", "tables", "process_macros.tex"), "w") as fh:
    fh.write("% generated by tools/phase1/inverter_deprecated/make_process_numbers.py -- do not edit\n")
    for k, val in MAC.items():
        fh.write(f"\\newcommand{{\\pc{k}}}{{{val}}}\n")
print(f"wrote {len(MAC)} macros; A trace: {len(hA)} property iterations, last |dTs| = {abs(tA['Ts_new'] - tA['Ts_guess']):.3f} K; "
      f"Osman via FD chain {R_os_fd:.2f} ({100 * (R_os_fd / 11.8 - 1):+.0f} %)")
