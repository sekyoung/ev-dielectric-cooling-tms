"""Small parts of the AC-110 loop (D69, 2026-11-29): pressure drops and masses from the datasheets saved in refs/datasheets/.

Used by calc/phase1/total_design_deprecated/phase2_loop.py (drive/turbo loop, fast-charge budget), calc/phase1/total_design_deprecated/power_chain.py (cold start) and
calc/phase1/total_design_deprecated/separate_baseline.py (D54).  AC-110 properties from calc/fluids.py at the stated temperature; SG = rho / 999.

F2  HYDAC LF 30 in-line filter, element 0030 D 010 BN (Betamicron low collapse, 10 um, size 30 only)
    (refs/datasheets/HYDAC_LF_InlineFilter_E12-E15.pdf, p. E15 "Sizing Information"):
    assembly dp = housing dp + element dp;
    element dp [psi] = K x Q [gpm] x (SUS / 141) x (SG / 0.86), K = 0.595 psi/gpm (table "0030 D XXX BN", 10 um);
    housing dp = curve dp x SG / 0.86, curve READ FROM THE PLOT (LF 30 housing: ~1.6 psi at 3 gpm, ~4.5 at 6, ~9.2 at 9)
      and fitted as 0.278 Q^1.59 psi (Q in gpm); turbulent, no viscosity term (datasheet formula).
    SUS from cSt by ASTM D2161 (exact form below 75 cSt).  Housing 100 bar, element BN4HC collapse 10 bar (datasheet
    prints "145 psid (420 bar)", inconsistent; 145 psid = 10 bar taken), fluid -30 to +100 C, bypass 3 bar (B3) or 6 bar,
    FKM seals option V, mass 1.8 lb = 0.82 kg with element (size 30).
V1  Rheinmetall (Pierburg) proportional coolant valve, passenger cars: up to 60 l/min, < 350 mbar at 60 l/min (water),
    coolant -40 to +90 C, no holding current, OBD II diagnosis (Rheinmetall product page, via web search 11-29; the page
    itself returned 404 when fetched). Kv = 3.6 / sqrt(0.35) = 6.1 m3/h (water, taken as the fully open port).
V2  Rheinmetall (Pierburg) 2-way ULTRA HIGH FLOW inline coolant poppet valve (refs/datasheets/Rheinmetall_CoolantValves_page.html):
    normally open ~80 mbar at 85 l/min, up to 200 l/min, 4.0 bar closed, leakage < 0.03 l/min;
    normally closed ~140 mbar at 85 l/min, up to 150 l/min, 2.0 bar, < 0.1 l/min.  Kv_NO = 5.1/sqrt(0.08) = 18.0,
    Kv_NC = 5.1/sqrt(0.14) = 13.6.  (Correction 11-29: the 3-way poppet valves of the same page go to 25/50 l/min only;
    the "80 mbar at 85 l/min" of the D69 draft belongs to this 2-way valve.)
V3  (D70, user 11-30) Rheinmetall (Pierburg) 3-way switching valve with position feedback, High Flow CSV: <= 50 l/min,
    < 200 mbar at 25 l/min -> Kv = 1.5 / sqrt(0.2) = 3.35 m3/h (water), media -40..+140 C, 1.8 bar closed, 12/24 V,
    SENT/analog feedback, fail-safe position "through the radiator" (refs/datasheets/Rheinmetall_CoolantValves_page.html);
    mass 0.5 kg ASSUMED (not published); viscosity factor Fv as for the other valves (calc/phase1/small_parts/v3_selection.py).
    Replaced the AMOT model E 1/2" EF wax valve (Kv 4.0, 7.5 kg): no element fully open at <= 53.6 C and rated >= 99.7 C.
F1  suction strainer: 5 kPa at 10 L/min and -20 C (budget, ASSUMED), laminar (dp ~ nu V).
F3  fast-charge strainer: 5 kPa at 120 L/min (budget, ASSUMED).
V5  fast-charge check valve (D72, calc/phase1/small_parts/v5_selection.py; used only if V2 were normally open -- D71/D73 chose normally-closed
    V2 without V5, so KV_V5 enters only the NO alternative of the FC budget): Circle Seal 264A1-10PP, 200 series inline poppet check,
    1-1/4" NPT, 6061 Al body, fluorosilicone O-ring (-80..+350 F), cracking 0.5-1 psig, zero leakage, Cv 23.2 (US) ->
    Kv = 23.2 / 1.156 = 20.1 m3/h, 0.73 kg (refs/datasheets/CircleSeal_CheckValves_Catalog.pdf pp. 3-8).
Valve dp formula (datasheets): dp [bar] = (Q [m3/h] / (Kv Fv))^2 SG.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math
import fluids

PSI = 6894.76
LPM_TO_M3H = 0.06
GPM = 3.78541                                   # L per US gallon

K_F2 = 0.595                                     # psi/gpm, HYDAC 0030 D 010 BN
M_F2 = 1.8 * 0.4536                              # kg, LF 30 with element
KV_V1 = 3.6 / math.sqrt(0.35)                    # 6.08 m3/h
KV_V2_NO, KV_V2_NC = 5.1 / math.sqrt(0.08), 5.1 / math.sqrt(0.14)
KV_V3, M_V3 = 1.5 / math.sqrt(0.2), 0.5          # D70: Rheinmetall High Flow CSV (AMOT 4.0 / 7.5 kg before 11-30)
DP_F1_REF, V_F1_REF, T_F1_REF = 5e3, 10.0, -20.0
DP_F3 = 5e3
KV_V5, M_V5 = 23.2 / 1.156, 1.60 * 0.4536
# P2 boost-branch check valve (16 mm / 1/2" NPT line, Circle Seal 200-series -4PP Al, CircleSeal_CheckValves_Catalog.pdf pp. 6-7):
# Cv = 6.6 -> Kv = 5.71 m3/h, mass 0.32 lb = 0.145 kg, cracking pressure 0.5 psig = 3.45 kPa (0.1 psig option available).
KV_CHK_P2, M_CHK_P2, DP_CRACK_P2 = 6.6 / 1.156, 0.32 * 0.4536, 0.5 * PSI
# P1 fast-charge isolation valve (16 mm line, Rheinmetall/Pierburg 2-Way Inline CSV NO (brochure F0054b), Rheinmetall_F0054b_2WayInlineCSV.pdf):
# 70 mbar at 25 L/min water -> Kv = 5.67 m3/h, <= 60 L/min, 3.0 bar closed, < 0.05 L/min leakage; mass 0.5 kg ASSUMED (same as V1/V3).
KV_ISO_P1, M_ISO_P1 = 1.5 / math.sqrt(0.07), 0.5
P_RELIEF = 170e3                                 # Pa gauge, V4 set point (DOE inverter inlet <= 25 psi = 172 kPa)


def _p(T):
    p = fluids.props("AC-110", T)
    return p, p["nu"] * 1e6, p["rho"] / 999.0


def sus(nu):
    """Saybolt Universal Seconds from kinematic viscosity [cSt] at 100 F basis (ASTM D2161)."""
    return 4.6324 * nu + (1.0 + 0.03264 * nu) / ((3930.2 + 262.7 * nu + 23.97 * nu ** 2 + 1.646 * nu ** 3) * 1e-5)


def dp_filter(v, T):
    """HYDAC LF 30 / 0030 D 010 BN assembly dp [Pa] at v [L/min], AC-110 at T [C]; returns (total, element, housing)."""
    _, nu, sg = _p(T)
    q = v / GPM
    el = K_F2 * q * sus(nu) / 141.0 * sg / 0.86 * PSI
    hs = 0.278 * q ** 1.59 * sg / 0.86 * PSI
    return el + hs, el, hs


def fv(nu):
    """AMOT viscosity correction of Kv (datasheet curve, log-linear 1 cSt -> 1.0, 100 cSt -> 0.68)."""
    return max(0.5, 1.0 - 0.16 * math.log10(max(nu, 1.0)))


def dp_kv(v, kv, T, viscous=True):
    """Valve dp [Pa] at v [L/min] for Kv [m3/h], AC-110 at T [C]; Fv applied when viscous."""
    _, nu, sg = _p(T)
    k = kv * (fv(nu) if viscous else 1.0)
    return (v * LPM_TO_M3H / k) ** 2 * sg * 1e5


def dp_check_p2(v, T):
    """P2 boost-branch check valve dp [Pa] at v [L/min]: cracking pressure + Kv flow term; 0 with the pump off."""
    return DP_CRACK_P2 + dp_kv(v, KV_CHK_P2, T) if v > 0 else 0.0


def dp_f1(v, T):
    """Suction strainer dp [Pa] (budget 5 kPa at 10 L/min, -20 C; laminar, ASSUMED)."""
    _, nu, _ = _p(T)
    _, nu_ref, _ = _p(T_F1_REF)
    return DP_F1_REF * (v / V_F1_REF) * (nu / nu_ref)


if __name__ == "__main__":
    for T in (30.0, 40.0, -20.0):
        for v in (10.0, 20.0):
            t, e, h = dp_filter(v, T)
            print(f"F2 {v:4.0f} L/min {T:5.0f} C: {t/1e3:6.1f} kPa (element {e/1e3:5.1f}, housing {h/1e3:4.1f});  "
                  f"V1 {dp_kv(v, KV_V1, T)/1e3:4.1f}  V3 {dp_kv(v, KV_V3, T)/1e3:4.1f}  F1 {dp_f1(v, T)/1e3:4.2f} kPa")
    for q in (80.0, 120.0):
        print(f"V2 at {q:.0f} L/min, 30 C: NO {dp_kv(q, KV_V2_NO, 30.0, False)/1e3:4.1f} kPa, NC {dp_kv(q, KV_V2_NC, 30.0, False)/1e3:4.1f} kPa")
