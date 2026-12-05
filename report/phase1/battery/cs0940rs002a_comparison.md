# Evaluation: 2018 Samsung SDI `CS0940RS002A` (94 Ah) vs. Existing Project Options

**Short answer:** Compared against our **2015 Samsung SDI 94 Ah** baseline, the 2018 `CS0940RS002A` datasheet is a **modest upgrade on discharge/drive rating** (explicitly clearing DOE 2024 `150 kW` peak current), **not** on thermal or fast-charge capability. Compared against our confirmed **BYD Short Blade 2.0 (`200S1P`)** fast-charge design, **`CS0940RS002A` is clearly worse** — it is limited to **~40 min** charging (`103–107 A`, ~1.1 C vs. USABC `4.8 C` / 10 min), lacks thermal conductivity/DCIR data needed for charging CFD, keeps the **`±0.03 mm`** slot tolerance bottleneck, and retains the `177` vs. `4×45` gap mismatch.

---

## 1. Side-by-Side Comparison

Sources: pasted `CS0940RS002A` (`Rev. 1.0`, `2018-08-28`) recalculation report, [Samsung_SDI_94Ah_Datasheet.pdf](../../../refs/datasheets/Samsung_SDI_94Ah_Datasheet.pdf) (`2015`), [fastcharge_cells.json](../../../results/fastcharge_cells.json), [batt_manifold_sb2.json](../../../results/batt_manifold_sb2.json), and [cfd_batt_sb2.json](../../../results/cfd_batt_sb2.json).

| Criterion | Existing Baseline: **SDI 94 Ah (2015)** | Candidate: **SDI `CS0940RS002A` (2018)** | Confirmed Selection: **BYD Short Blade 2.0** | Verdict (`CS0940RS002A`) |
|---|---|---|---|---|
| **Pack config / $E$ / cell mass** | `177S1P`, `61.23 kWh`, `368.2 kg` (`2.08 kg`/cell) | `177S1P`, `61.23 kWh`, `≤ 371.7 kg` (`≤ 2.10 kg`/cell) | `200S1P`, `89.70 kWh`, `496.0 kg` (`2.48 kg`/cell) | Lighter (`-124 kg`) than SB 2.0; ~same as 2015 |
| **DOE 2024 `150 kW` peak** | ❌ Failed (`122.5 kW` at 2 C xlsx / `409–413 A` 5 s DS) | ✅ **Passes** (`180–196 A` cont., `413 A` 150 s pulse vs. `235.5 A` @ 650 V, `286 A` @ 525 V) | ✅ **Passes** (`1,435 kW` @ 16 C; Batemo `594 kW`) | Better than 2015 spec note; cleared by SB 2.0 too |
| **USABC 2025 `4.8 C` (10 min, 10→80 %)** | ❌ `1.5 C` (`~0.5 C` cont. DS) | ❌ **~40 min** (`103 A` @ 25 °C / `107 A` @ 30 °C; `39.48 min` CC min at `100 A` before CV taper) | ✅ **Passes** (`5.8 C` avg `10–97 %` / 9 min, `8 C` peak; `62.63 °C` 3-D CHT at `4.8 C`) | **~4× too slow** for 10-min target |
| **Charging thermal data & CFD** | `0.75–0.99 mΩ` DCIR + workbook $c_p, k$; `55 kW` CFD `37.3 °C` (`57 K` 1-D bound at `4.8 C`) | **Missing** (no charge DCIR, $c_p$, $k_\perp$, $k_\parallel$; only AC 1 kHz `0.3–0.6 mΩ` $\Rightarrow$ core temp **cannot be computed**) | Complete (`0.65 mΩ`, `c_p = 1420`, `21 / 1.15 W/(m·K)`); 3-D CHT **`62.63 °C`** (`30 °C`) / `52.8–57.9 °C` (`20 °C` bypass) | **Unverified thermally**; thick `45.2 mm` cell hurts at high C |
| **Drive manifold (`10 L/min`)** | `4 × 45 Z/U` (`865 Pa`, `f_min = 0.948`, `f_wc = 0.911`, `5.25 L`) | `4 × 45 Z/U` (**`865.35 Pa`**, `f_min = 0.9477`, `f_wc = 0.9109`, `5.26 L`) | `4 × 51 Z/U` (**`269 Pa`**, `f_min = 0.9351`, `f_wc = 0.897`, `8.06 L`) | `3.2×` higher drive Δp than SB 2.0 (`865` vs `269 Pa`) |
| **Slot tolerance & yield** | `1.5 × 1.0 mm`, needs **`±0.03 mm`** (`5 %` yield at `±0.05 mm`) | Same `1.5 × 1.0 mm` **`±0.03 mm`** bottleneck (plus `+9–17 mm` row growth & `7 mm` vent clearance check) | **`1.5 × 1.5 mm`**, **`100 %` MC yield at `±0.05 mm`** | Inherits tight EDM/fine-blanking bottleneck |
| **Cell-to-gap count match** | `177` cells / `178` gaps vs. `4 × 45 = 180` network mismatch | Still mismatched (`177` cells vs. `4×45=180` or asymmetric `[45,45,44,44]`) | **Exact symmetric `4 × 50 = 200` cells, `4 × 51 = 204` gaps** | SB 2.0 eliminates geometry mismatch |
| **Thermal runaway (Chemistry)** | NMC (`~210 °C` onset) | NMC (`~210 °C` onset) | LFP-class (`~270 °C` onset, 4-cell SC test) | SB 2.0 has higher thermal margin |

---

## 2. Key Takeaways

1. **Better than the 2015 SDI baseline *if* 40-min charging is accepted (drive-only pack):**
   - `CS0940RS002A` fixes the `150 kW` discharge uncertainty (`180–196 A` continuous, `413 A` 150 s pulse) and doubles the datasheet continuous charge limit (`~0.5 C → ~1.1 C`, `39.48 min` arithmetic lower bound at `100 A`) while keeping the lighter `61.23 kWh / ≤ 371.7 kg` `177S1P` packaging (`+9 to +16.65 mm` jig adjustment for the `45.2 ± 0.17 mm` cell thickness).
   - However, because the 2018 specification omits charge DCIR, specific heat, and anisotropic $k$, it provides **less** thermal modeling evidence than our existing 2015 + workbook dataset (`battery_notes.typ` `§§2–5`).

2. **Clearly inferior to BYD Short Blade 2.0 (`200S1P`) as the project's primary option:**
   - **Fails USABC 2025 fast charging:** Even at `25–30 °C`, `CS0940RS002A` requires **`≥ 39.48 min`** (`~4×` slower than our `10 min / 4.8 C` target).
   - **Inferior dual-mode hydraulics & manufacturability:** Keeping the `45 mm` thick `177S1P` format locks the manifold into `1.5 × 1.0 mm` slots (`±0.03 mm` stamping bottleneck, `865 Pa` drive Δp, `177` vs `4×45` mismatch), whereas **BYD Short Blade 2.0 (`4 × 51 Z/U`, `1.5 × 1.5 mm`)** gives `269 Pa` in drive, `100 %` yield at `±0.05 mm`, exact `4 × 50` cell symmetry, and verified `62.63 °C` (`30 °C` inlet) / `52.8–57.9 °C` (`20 °C` bypass) in 10-min `4.8 C` fast charging.

**Recommendation:** **Keep BYD Short Blade 2.0 (`200S1P`) as the selected design.** Record `CS0940RS002A` only as a verified `150 kW`-capable fallback for the legacy `61.2 kWh` / `~40-min` charging envelope, not as a replacement for the `10-min` fast-charge architecture.
