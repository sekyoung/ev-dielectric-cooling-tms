"""E2 = hybrid single/two-phase cooling (Sung & Mudawar 2008): strongly subcooled R-1336mzz(Z) fed by slots into the pin
channel of the M2 plate, on the ceramic-free Cu 3 mm package (E). CHF check by the Sung & Mudawar 2006 scheme.
(User 11-09: use this method and these correlations although our velocities are partly outside their range; assume the
fluid's electrical/electrochemical effects on live Cu are negligible.)

Method, Sung & Mudawar 2006 (refs/Sung-Mudawar_2006_IJHMT_CHF-correlation..., Eq. 7, MAE 8.4 % for PF-5052):
    q_m A_total = q_m,jet A_jet + q_m,ch (A_total - A_jet),  A_jet = W L_jet (slot footprint)
  q_m,jet: Mudawar & Wadsworth 1991, Eq. (12) (refs/Mudawar-Wadsworth_1991_..., checked on the scanned page; FC-72,
    1 < U < 13 m/s, 0.127 < W < 0.508 mm, 0.508 < H < 5.08 mm, dT_sub 0-40 K, rho_f/rho_g 93-102, MAD 7.4 %):
    q_m/(rho_g h_fg U) = 0.0786 (rho_f/rho_g)^(2/3) [1 + cp dT/h_fg]^(1/3) [1 + 0.058 rho_f cp dT/(rho_g h_fg)]^(2/3)
                         [W/(L-W)]^0.396 [sigma/(rho_f U^2 (L-W))]^0.149
  q_m,ch: Mudawar & Maddox 1989 as printed in Sung & Mudawar 2006, Table 2:
    q_m/(rho_g h_fg U_ch) = 0.161 (rho_f/rho_g)^(15/23) (L/D)^(7/23) [1 + 0.021 rho_f cp dT/(rho_g h_fg)]^(16/23)
                            [1 + cp dT/h_fg]^(7/23) [sigma/(rho_f U_ch^2 L)]^(8/23)
Mapping to M2 (calc/phase1/inverter_deprecated/phase15_twophase.py): two 1 mm inlet slots over the die-column centres, slot length L_jet = 34 mm,
unit cell L = 15 mm between outlets (W/(L-W) = 1/14), confinement height = pin height 6 mm. Channel part: frontal velocity
of the 6 x 34 mm lane (flow splits to both sides of each slot), L = 7 mm (slot edge to outlet), D = lane hydraulic
diameter, subcooling left at the outlet (conservative). Two bases for the comparison, as the truth lies between them:
  flat  : correlation CHF vs heat flux into the cooler base plane (3-D FD); no credit for the pins' area (lower bound)
  wetted: correlation CHF vs the wetted-surface flux q_base h/h_b (the Phase 1.5 Zuber basis; full credit, upper bound)
Below 1 m/s the correlations are extrapolated (Mudawar & Wadsworth describe a separate low-velocity regime there);
the Zuber pool CHF is printed for reference, and the slot velocity that would give margin 1.5 is solved for.
Fluid: R-1336mzz(Z) saturated at the DOE pressure limit (63.8 C), CoolProp EOS; sigma from phase15_r1336.transport_Z.
Heat transfer: the Phase 1.5 D model (Cooper nucleate boiling, model.evaluate_D) gives h_b; T_j = T_sat + Q R_FD / A
(nucleate boiling wall ~ T_sat + superheat even with subcooled bulk). The Sung & Mudawar 2008 h_nb correlation is not used.
Writes results/phase1/inverter_deprecated/e2_hybrid_chf.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/e2_hybrid_chf.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import numpy as np
import CoolProp.CoolProp as CP
import model as M
import stack
import fd_conduction as FD
import phase15_twophase as P15

ROOT = projpaths.ROOT
Z = P15.Z
Ts = P15.FLUIDS[Z]["T"]
s = P15.sat(Z, Ts)
tr = P15.FLUIDS[Z]["tr"](Ts)
rf, rg, hfg, sig = s["rl"], s["rv"], s["hfg"], tr["sigma"]
cp = CP.PropsSI("C", "T", Ts + 273.15, "Q", 0, Z)
g = P15.G_M
W, LJ, LC, HF = 1e-3, 34e-3, 15e-3, g["Hf"]
L_ch, D_ch = (LC - W) / 2, 2 * HF * LJ / (HF + LJ)
LPM = M.LPM
Q_MOD = M.N_DIE * M.BASIS["Q_die"]


def chf_jet(U, dT, w=W, l=LC):
    return rg * hfg * U * 0.0786 * (rf / rg) ** (2 / 3) * (1 + cp * dT / hfg) ** (1 / 3) \
        * (1 + 0.058 * rf * cp * dT / (rg * hfg)) ** (2 / 3) * (w / (l - w)) ** 0.396 \
        * (sig / (rf * U ** 2 * (l - w))) ** 0.149


def chf_ch(U, dT, l=L_ch, d=D_ch):
    return rg * hfg * U * 0.161 * (rf / rg) ** (15 / 23) * (l / d) ** (7 / 23) \
        * (1 + 0.021 * rf * cp * dT / (rg * hfg)) ** (16 / 23) * (1 + cp * dT / hfg) ** (7 / 23) \
        * (sig / (rf * U ** 2 * l)) ** (8 / 23)


# heat flux into the cooler base: M2 boiling h_b (Phase 1.5 D model) on DBC and on ceramic-free Cu 3 mm
Rc, A_fp = M.conduction(stack.DBC_STACK)
r = M.evaluate_D(g, M.BASIS, Rc, A_fp, 0.8e-3, fluid=Z, Tsat=Ts, transport=tr)
pk, FDMAP = {}, {}
for pkg, kw in (("DBC", {}), ("CF3", dict(layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0)))):
    fd = FD.solve(r["hb"], 0.5, 4, **kw)
    q = fd["q_base"]
    FDMAP[pkg] = fd
    under = np.zeros(q.shape[0], bool)
    for xs in P15.SLOTS_X:
        under |= np.abs(fd["xc_mm"] - xs) <= W * 1e3 / 2
    pk[pkg] = dict(q_peak=float(q.max()), q_mean=float(Q_MOD / (30e-3 * 34e-3)), wet=r["info"]["h_tp"] / r["hb"],
                   q_peak_slot=float(q[under].max()), q_peak_channel=float(q[~under].max()),
                   Tj=Ts + M.BASIS["Q_die"] * fd["R_fd"] * 1e-6 / M.A_DIE)

if __name__ == "__main__":
    rows = []
    for Q_lpm in (r["Qmod_lpm"], 10 / 3):
        Qv = Q_lpm * LPM
        U = Qv / (2 * W * LJ)
        U_ch = (Qv / 4) / (HF * LJ)
        dT_bulk = Q_MOD / (Qv * rf * cp)
        for dT in (0, 10, 20, 30, 40):
            dT_out = max(dT - dT_bulk, 0.0)
            qj, qc = chf_jet(U, dT), chf_ch(U_ch, dT_out)
            qh = (qj * W + qc * (LC - W)) / LC
            x_out = max(dT_bulk - dT, 0.0) * cp / hfg                      # outlet quality if the bulk saturates
            rows.append(dict(Q_lpm=Q_lpm, U_jet=U, U_ch=U_ch, dT_sub=dT, T_in=Ts - dT, dT_bulk=dT_bulk, dT_out=dT_out,
                             x_out_est=x_out, q_jet=qj, q_ch=qc, q_hybrid=qh,
                             margin_peak_CF3=qh / pk["CF3"]["q_peak"], margin_mean=qh / pk["CF3"]["q_mean"],
                             margin_peak_DBC=qh / pk["DBC"]["q_peak"],
                             margin_peak_CF3_wet=qh / (pk["CF3"]["q_peak"] * pk["CF3"]["wet"]),
                             local_jet_wet=qj / (pk["CF3"]["q_peak_slot"] * pk["CF3"]["wet"]),
                             local_ch_wet=qc / (pk["CF3"]["q_peak_channel"] * pk["CF3"]["wet"]),
                             local_jet_flat=qj / pk["CF3"]["q_peak_slot"], local_ch_flat=qc / pk["CF3"]["q_peak_channel"]))

    def U_needed(dT, target, wet):
        """Slot velocity at which the hybrid CHF reaches target x peak flux (CF3), same slot/cell geometry, U_ch scaled with U."""
        lo, hi = 0.05, 50.0
        q_ref = pk["CF3"]["q_peak"] * (pk["CF3"]["wet"] if wet else 1.0)
        for _ in range(60):
            U = math.sqrt(lo * hi)
            qh = (chf_jet(U, dT) * W + chf_ch(U * 2 * W / (2 * HF), dT) * (LC - W)) / LC
            lo, hi = (U, hi) if qh < target * q_ref else (lo, U)
        return U


    need = {f"dT{dT}": dict(flat=U_needed(dT, 1.5, False), wet=U_needed(dT, 1.5, True)) for dT in (0, 20, 40)}
    zuber = r["info"]["q_chf"]
    ranges = dict(U_jet_mps=[min(x["U_jet"] for x in rows), max(x["U_jet"] for x in rows), "1-13"],
                  W_mm=[W * 1e3, "0.127-0.508"], H_mm=[HF * 1e3, "0.508-5.08"], W_over_LminusW=[W / (LC - W), "0.010-0.042"],
                  rho_ratio=[rf / rg, "93-102 (FC-72)"])
    out = dict(fluid=Z, Tsat=Ts, p_bar=s["p"] / 1e5, rho_f=rf, rho_g=rg, h_fg=hfg, cp_f=cp, sigma=sig, hb_M2=r["hb"],
               heat_flux=pk, rows=rows, ranges=ranges, zuber_pool=zuber, U_for_margin_1p5=need)
    json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "e2_hybrid_chf.json"), "w"), indent=1)

    print(f"R-1336mzz(Z) at T_sat {Ts:.1f} C ({s['p'] / 1e5:.2f} bar): rho_f/rho_g {rf / rg:.1f}, h_fg {hfg / 1e3:.1f} kJ/kg, "
          f"cp {cp:.0f}, sigma {sig * 1e3:.2f} mN/m")
    for k, v in pk.items():
        print(f"{k}: M2 h_b {r['hb']:.0f} W/m2K -> T_j,max {v['Tj']:.1f} C; base heat flux peak {v['q_peak'] / 1e4:.1f} "
              f"(under slots {v['q_peak_slot'] / 1e4:.1f}, elsewhere {v['q_peak_channel'] / 1e4:.1f}), mean {v['q_mean'] / 1e4:.1f} W/cm2")
    print("| Q [L/min] | U_jet [m/s] | dT_sub in [K] | T_in [C] | dT_sub out [K] | q_jet | q_ch | q_hybrid [W/cm2] | "
          "margin peak flat (CF3) | margin peak flat (DBC) | margin mean flat | margin peak wetted (CF3) | local jet / channel, wetted (CF3) |")
    for x in rows:
        print(f"| {x['Q_lpm']:.2f} | {x['U_jet']:.2f} | {x['dT_sub']} | {x['T_in']:.1f} | {x['dT_out']:.1f} | "
              f"{x['q_jet'] / 1e4:.0f} | {x['q_ch'] / 1e4:.0f} | {x['q_hybrid'] / 1e4:.1f} | {x['margin_peak_CF3']:.2f} | "
              f"{x['margin_peak_DBC']:.2f} | {x['margin_mean']:.2f} | {x['margin_peak_CF3_wet']:.2f} | "
              f"{x['local_jet_wet']:.2f} / {x['local_ch_wet']:.2f} |")
    print("ranges (ours vs correlation):", {k: v for k, v in ranges.items()})
    print(f"wetted/base flux ratio h_tp/h_b {pk['CF3']['wet']:.3f}; Zuber pool CHF {zuber / 1e4:.1f} W/cm2 "
          f"(vs hybrid at 0.82 m/s, 40 K: {rows[-1]['q_hybrid'] / 1e4:.1f})")
    print("slot velocity for margin 1.5 at the CF3 hot spot [m/s]:", {k: {b: round(u, 2) for b, u in v.items()} for k, v in need.items()})
