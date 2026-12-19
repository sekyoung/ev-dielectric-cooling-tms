"""PR6 final-talk hero & custom figures (report/team_brief/2026_12_16_PR6/figs/):
  pr6_title_hero.png      slide 1: 3-D copper F-2 gyroid on dark navy gradient (3200 x 1800, no text)
  pr6_s06_loop_temp.png   slide 6: sizing-point (100 kW / 40 C) loop with temperature-coloured pipes
  pr6_s11_conclusion.png  slide 11: three verdict tiles + 6-group open-items roadmap (data/design/bench)

Run: /home/<user>/Desktop/thermoproject/.venv/bin/python tools/team_brief/make_pr6_hero.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, Normalize  # noqa: E402
from matplotlib.cm import ScalarMappable  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402
from skimage.measure import marching_cubes  # noqa: E402
import numpy as np  # noqa: E402

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "team_brief", "2026_12_16_PR6", "figs")
os.makedirs(OUT, exist_ok=True)

# Deck palette (spec_visual_common.md)
COL_BATT = "#2E9E5B"   # battery (green)
COL_INV = "#2F6DB5"    # inverter (blue)
COL_MOT = "#E07B24"    # motor (orange)
COL_OIL = "#E8A317"    # AC-110 oil / loop (amber)
COL_REF = "#7B4FA8"    # refrigerant / chiller (purple)
COL_RAD = "#7A8A99"    # radiator / ambient air (slate)
COL_RISK = "#D64545"   # open / risk accent (red)
INK = "#1A1A1A"
SUB = "#5A5A5A"

# Diverging temperature colour map: cold -> hot, fixed 25-85 C
TEMP_CMAP = LinearSegmentedColormap.from_list(
    "pr6_temp",
    [(0.0, "#2C7BB6"), (0.5, "#FFFFBF"), (1.0, "#D7191C")],
    N=256,
)
TEMP_NORM = Normalize(vmin=25.0, vmax=85.0, clip=True)

# F-2 gyroid parameters (C_inverter_selection.tex tab:inv-lattice, 03a_inverter.tex)
F2_GYROID = dict(a_mm=2.5, H_mm=4.0, phi_root=0.5, phi_cover=0.8)

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.family": "DejaVu Sans",
})


def load_json(name):
    with open(projpaths.res(name)) as f:
        return json.load(f)


LM = load_json("loop_model.json")
SM = load_json("separate_model.json")


def check_numbers():
    """Assert every plotted value against results JSONs."""
    pk40 = LM["best"]["peak_40"]
    assert pk40["T_bat_in"] == 30.0
    assert round(pk40["T_inv_in"], 1) == 37.6
    assert round(pk40["T_inv_out"], 1) == 40.4
    assert round(pk40["T_mot_in"], 1) == 37.6
    assert round(pk40["T_mot_out"], 1) == 79.7
    assert round(pk40["T_rad_out"], 1) == 48.8
    assert round(pk40["T_ch_out"], 1) == 14.9
    assert round(pk40["T_evap"], 1) == 5.1
    assert round(pk40["Tj_inv"], 1) == 73.4
    assert pk40["V_lpm"] == 10.0
    assert pk40["V_boost"] == 8.0
    assert pk40["V_motor"] == 8.0
    assert pk40["V_chiller"] == 10.0
    assert pk40["V_battery"] == 18.0
    assert pk40["x"] == 0.0
    assert round(pk40["Q_batt"] / 1e3, 2) == 4.05
    assert round(pk40["Q_inv"] / 1e3, 2) == 0.84
    assert round(pk40["Q_mot"] / 1e3, 2) == 9.99
    assert round(pk40["Q_rad"] / 1e3, 2) == 7.33
    assert round(pk40["Q_ch"] / 1e3, 2) == 7.59
    assert round(pk40["Q_ch_max"] / 1e3, 2) == 8.66
    assert round(pk40["W_comp"] / 1e3, 2) == 3.06
    assert round(pk40["COP"], 2) == 2.48
    assert round(pk40["dp"]["total"] / 1e3) == 58
    assert round(pk40["dp"]["boost"] / 1e3) == 44
    assert round(pk40["W_pump"]) == 34
    assert round(pk40["W_boost"]) == 23

    # Slide 11 assertions
    for cname in ("cont_25", "cont_40", "peak_25", "peak_40", "p150_25", "p150_40"):
        c = LM["best"][cname]
        assert c["feasible"] is True, cname
        assert c["T_bat_in"] == 30.0, cname
        assert c["Tj_inv"] <= 100.0, (cname, c["Tj_inv"])
    assert round(SM["points"]["peak_40"]["integrated"]["aux"] / 1e3, 1) == 3.1
    assert round(SM["points"]["peak_40"]["separate"]["aux"] / 1e3, 2) == 0.96
    assert SM["points"]["p150_40"]["separate"]["feasible"] is False
    assert round(SM["points"]["p150_40"]["separate"]["drive"]["T_mot_out"]) == 114
    assert round(LM["best"]["p150_40"]["T_mot_out"]) == 94


# ---------------------------------------------------------------------------
# 1. Title hero: 3-D copper F-2 gyroid on dark navy gradient (3200 x 1800 px)
# ---------------------------------------------------------------------------
def make_title_hero():
    """Full-bleed 16:9 (3200 x 1800 px) hero image: copper F-2 gyroid on dark navy gradient, no text."""
    fig = plt.figure(figsize=(16.0, 9.0), dpi=200)

    # Smooth dark navy background gradient, calm/dark on the left 45 %, subtle warm studio glow right
    ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    gh, gw = 450, 800
    yy, xx = np.mgrid[0:gh, 0:gw]
    u = xx / float(gw - 1)   # 0 (left) .. 1 (right)
    v = yy / float(gh - 1)   # 0 (top) .. 1 (bottom)

    # Base horizontal + slight vertical gradient: deep calm navy on left -> richer slate-navy right
    t_x = np.clip((u - 0.30) / 0.70, 0.0, 1.0) ** 1.35
    c_left = np.array([7.0, 15.0, 29.0]) / 255.0      # #070F1D
    c_right = np.array([20.0, 38.0, 64.0]) / 255.0    # #142640
    bg = c_left[None, None, :] * (1.0 - t_x[:, :, None]) + c_right[None, None, :] * t_x[:, :, None]

    # Subtle bottom darkening for the quiet team/date/QR strip
    bot_fade = np.clip((v - 0.72) / 0.28, 0.0, 1.0) ** 1.6
    bg *= (1.0 - 0.32 * bot_fade[:, :, None])

    # Soft warm copper studio halo behind the gyroid on the right (x=0.74, y=0.47)
    r2 = ((u - 0.74) / 0.28) ** 2 + ((v - 0.47) / 0.36) ** 2
    glow = np.exp(-1.5 * r2) * 0.14
    glow_col = np.array([0.88, 0.50, 0.20])
    bg = np.clip(bg + glow[:, :, None] * glow_col[None, None, :], 0.0, 1.0)

    # Subtle cool rim glow at upper-right corner
    r2_cool = ((u - 0.88) / 0.30) ** 2 + ((v - 0.14) / 0.30) ** 2
    bg = np.clip(bg + (np.exp(-1.8 * r2_cool) * 0.06)[:, :, None] * np.array([0.22, 0.48, 0.78])[None, None, :], 0.0, 1.0)

    ax_bg.imshow(bg, aspect="auto", interpolation="bicubic")
    ax_bg.set_axis_off()

    # Graded F-2 gyroid: 3 x 3 unit cells = 7.5 x 7.5 x 4.0 mm
    a = F2_GYROID["a_mm"]
    h = F2_GYROID["H_mm"]
    phi0, phi1 = F2_GYROID["phi_root"], F2_GYROID["phi_cover"]
    n_cells = 3.0
    L = n_cells * a

    s_ = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
    Xs, Ys, Zs = np.meshgrid(s_, s_, s_, indexing="ij")
    fp = np.sort((np.sin(Xs) * np.cos(Ys) + np.sin(Ys) * np.cos(Zs) + np.sin(Zs) * np.cos(Xs)).ravel())
    c_of_phi = lambda p: np.interp(p, np.linspace(0.0, 1.0, fp.size), fp)  # noqa: E731

    nx, ny, nz = 96, 96, 56
    xg = np.linspace(0.0, L, nx)
    yg = np.linspace(0.0, L, ny)
    zg = np.linspace(0.0, h, nz)
    X, Y, Z = np.meshgrid(xg, yg, zg, indexing="ij")
    k = 2.0 * np.pi / a
    f_val = np.sin(k * X) * np.cos(k * Y) + np.sin(k * Y) * np.cos(k * Z) + np.sin(k * Z) * np.cos(k * X)
    phi_z = phi0 + (phi1 - phi0) * (Z / h)
    g = f_val - c_of_phi(phi_z)  # solid where g > 0

    fluid_frac = float(np.mean(g <= 0.0))
    assert abs(fluid_frac - 0.5 * (phi0 + phi1)) < 0.015, fluid_frac

    dx, dy, dz = xg[1] - xg[0], yg[1] - yg[0], zg[1] - zg[0]
    g_pad = np.pad(g, 1, mode="constant", constant_values=-1.0)
    verts, faces, _, _ = marching_cubes(g_pad, level=0.0, spacing=(dx, dy, dz))
    verts -= np.array([dx, dy, dz])

    tris = verts[faces]
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    normals = -np.cross(v1 - v0, v2 - v0)
    nlen = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(nlen, 1e-12)

    # Centroids for gentle depth/cavity ambient occlusion
    cent = tris.mean(axis=1)
    z_norm = np.clip(cent[:, 2] / h, 0.0, 1.0)
    dist_edge = np.minimum.reduce([
        cent[:, 0], L - cent[:, 0],
        cent[:, 1], L - cent[:, 1],
        cent[:, 2], h - cent[:, 2],
    ])
    ao = 0.72 + 0.28 * np.exp(-dist_edge / 1.15) * (0.75 + 0.25 * z_norm)

    # Soft studio 3-point lighting: warm key + cool navy fill + crisp rim
    l_key = np.array([-0.38, -0.62, 0.68]); l_key /= np.linalg.norm(l_key)
    l_fill = np.array([0.70, -0.35, 0.55]); l_fill /= np.linalg.norm(l_fill)
    l_rim = np.array([0.25, 0.85, 0.45]); l_rim /= np.linalg.norm(l_rim)
    view_dir = np.array([0.60, -0.68, 0.42]); view_dir /= np.linalg.norm(view_dir)
    half_key = l_key + view_dir; half_key /= np.linalg.norm(half_key)

    d_key = np.clip(normals @ l_key, 0.0, 1.0)
    d_fill = np.clip(normals @ l_fill, 0.0, 1.0)
    d_rim = np.clip(normals @ l_rim, 0.0, 1.0)
    spec = np.clip(normals @ half_key, 0.0, 1.0) ** 18

    base_cu = np.array([0.84, 0.47, 0.22])
    cool_fill = np.array([0.24, 0.40, 0.62])
    warm_spec = np.array([1.00, 0.82, 0.62])

    rgb = (
        base_cu[None, :] * (0.20 + 0.78 * d_key[:, None]) * ao[:, None]
        + cool_fill[None, :] * (0.16 * d_fill[:, None]) * ao[:, None]
        + base_cu[None, :] * (0.22 * d_rim[:, None])
        + warm_spec[None, :] * (0.38 * spec[:, None])
    )
    rgb = np.clip(rgb, 0.0, 1.0)

    # Place gyroid squarely on the right 55 %, leaving left 45 % dark & clear with right breathing room
    ax_3d = fig.add_axes([0.39, -0.02, 0.59, 1.04], projection="3d")
    mesh = Poly3DCollection(tris, facecolors=rgb, edgecolors="none", antialiaseds=False)
    ax_3d.add_collection3d(mesh)
    ax_3d.set_xlim(-0.55, L + 0.55)
    ax_3d.set_ylim(-0.55, L + 0.55)
    ax_3d.set_zlim(-0.25, h + 0.25)
    ax_3d.set_box_aspect((L + 1.1, L + 1.1, h + 0.5))
    ax_3d.view_init(elev=25, azim=-46)
    ax_3d.set_axis_off()
    ax_3d.patch.set_alpha(0.0)

    path = os.path.join(OUT, "pr6_title_hero.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)

    # Verify exact 3200 x 1800 px dimensions
    img = plt.imread(path)
    assert img.shape[:2] == (1800, 3200), img.shape
    print("->", os.path.relpath(path, ROOT), img.shape[:2])


# ---------------------------------------------------------------------------
# 2. Slide 6: Temperature-coloured integrated loop schematic (~14.2 x 4.4 cm)
# ---------------------------------------------------------------------------
TEMP_NORM_S06 = Normalize(vmin=10.0, vmax=85.0, clip=True)


def _temp_color(T_c):
    return TEMP_CMAP(TEMP_NORM_S06(T_c))


def _draw_pipe(ax, pts, T_c, lw=6.5, arrow_at=None, zorder=2):
    """Draw a thick temperature-coloured oil pipe with a crisp dark casing."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    col = _temp_color(T_c)
    ax.plot(xs, ys, color="#404040", lw=lw + 2.2, solid_capstyle="round", solid_joinstyle="round", zorder=zorder)
    ax.plot(xs, ys, color=col, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=zorder + 0.2)
    if arrow_at is not None:
        for seg_idx, frac in arrow_at:
            p0 = np.array(pts[seg_idx], dtype=float)
            p1 = np.array(pts[seg_idx + 1], dtype=float)
            v = p1 - p0
            L = np.linalg.norm(v)
            if L < 1e-6:
                continue
            u = v / L
            tip = p0 + frac * v
            base = tip - u * 0.24
            ax.annotate(
                "", xy=tip, xytext=base,
                arrowprops=dict(arrowstyle="-|>,head_length=0.78,head_width=0.50",
                                facecolor=col, edgecolor="#222222", lw=1.25),
                zorder=zorder + 1.0,
            )


def _draw_temp_pill(ax, x, y, text, T_c, fontsize=11.5, zorder=7):
    """Compact high-contrast pill badge for key node temperature / flow."""
    col = _temp_color(T_c)
    ax.text(
        x, y, text, ha="center", va="center", fontsize=fontsize, fontweight="bold", color=INK,
        bbox=dict(boxstyle="round,pad=0.22,rounding_size=0.35", facecolor="white", edgecolor=col, lw=2.3),
        zorder=zorder,
    )


def _draw_icon_battery(ax, cx, cy, r, col):
    ax.add_patch(FancyBboxPatch((cx - r * 0.90, cy - r * 0.66), r * 1.65, r * 1.32,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor="white", edgecolor=col, lw=2.1, zorder=6))
    ax.add_patch(Rectangle((cx + r * 0.77, cy - r * 0.28), r * 0.22, r * 0.56,
                           facecolor=col, edgecolor="none", zorder=6))
    for i in range(3):
        ax.add_patch(Rectangle((cx - r * 0.68 + i * r * 0.48, cy - r * 0.42), r * 0.34, r * 0.84,
                               facecolor=col, alpha=0.88, edgecolor="none", zorder=6))


def _draw_icon_pump(ax, cx, cy, r, col):
    ax.add_patch(Circle((cx, cy), r * 0.88, facecolor="white", edgecolor=col, lw=2.2, zorder=6))
    tri = Polygon([
        (cx - r * 0.34, cy - r * 0.48),
        (cx - r * 0.34, cy + r * 0.48),
        (cx + r * 0.58, cy),
    ], closed=True, facecolor=col, edgecolor="none", zorder=6)
    ax.add_patch(tri)


def _draw_icon_inverter(ax, cx, cy, r, col):
    ax.add_patch(FancyBboxPatch((cx - r * 0.68, cy - r * 0.68), r * 1.36, r * 1.36,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor=col, alpha=0.18, edgecolor=col, lw=2.0, zorder=6))
    ax.add_patch(Rectangle((cx - r * 0.36, cy - r * 0.36), r * 0.72, r * 0.72,
                           facecolor=col, edgecolor="none", zorder=6))
    for s in (-0.35, 0.0, 0.35):
        ax.plot([cx + s * r, cx + s * r], [cy + r * 0.68, cy + r * 0.96], color=col, lw=1.6, zorder=6)
        ax.plot([cx + s * r, cx + s * r], [cy - r * 0.68, cy - r * 0.96], color=col, lw=1.6, zorder=6)
        ax.plot([cx - r * 0.68, cx - r * 0.96], [cy + s * r, cy + s * r], color=col, lw=1.6, zorder=6)
        ax.plot([cx + r * 0.68, cx + r * 0.96], [cy + s * r, cy + s * r], color=col, lw=1.6, zorder=6)


def _draw_icon_motor(ax, cx, cy, r, col):
    ax.add_patch(Circle((cx, cy), r * 0.88, facecolor=col, alpha=0.16, edgecolor=col, lw=2.2, zorder=6))
    ax.add_patch(Circle((cx, cy), r * 0.46, facecolor="white", edgecolor=col, lw=1.8, zorder=6))
    ax.text(cx, cy - 0.01, "M", ha="center", va="center", fontsize=10.5, fontweight="bold", color=col, zorder=7)


def _draw_icon_radiator(ax, cx, cy, r, col):
    ax.add_patch(FancyBboxPatch((cx - r * 0.86, cy - r * 0.68), r * 1.72, r * 1.36,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor="white", edgecolor=col, lw=2.1, zorder=6))
    for i in range(4):
        xi = cx - r * 0.54 + i * r * 0.36
        ax.plot([xi, xi], [cy - r * 0.54, cy + r * 0.54], color=col, lw=1.9, zorder=6)


def _draw_icon_chiller(ax, cx, cy, r, col):
    ax.add_patch(FancyBboxPatch((cx - r * 0.82, cy - r * 0.68), r * 1.64, r * 1.36,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor=col, alpha=0.15, edgecolor=col, lw=2.1, zorder=6))
    xs = [cx - r * 0.54, cx - r * 0.18, cx + r * 0.18, cx + r * 0.54]
    ys = [cy - r * 0.42, cy + r * 0.42, cy - r * 0.42, cy + r * 0.42]
    ax.plot(xs, ys, color=col, lw=2.1, zorder=6)


def _draw_icon_tank(ax, cx, cy, r, col):
    ax.add_patch(FancyBboxPatch((cx - r * 0.72, cy - r * 0.68), r * 1.44, r * 1.36,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="white", edgecolor=col, lw=2.1, zorder=6))
    ax.add_patch(Rectangle((cx - r * 0.66, cy - r * 0.62), r * 1.32, r * 0.72,
                           facecolor=col, alpha=0.38, edgecolor="none", zorder=6))
    ax.plot([cx - r * 0.66, cx + r * 0.66], [cy + r * 0.10, cy + r * 0.10], color=col, lw=1.8, zorder=6)


def _draw_part_card(ax, x, y, w, h, title, val_text, role_col, icon_fn, tint_alpha=0.08):
    """Draw a bold, compact component box: big role icon + part name + one value line."""
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.16",
        facecolor="white", edgecolor=role_col, lw=2.5, zorder=4,
    ))
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.16",
        facecolor=role_col, alpha=tint_alpha, edgecolor="none", zorder=4.1,
    ))
    icon_r = min(h * 0.36, 0.35)
    icon_cx = x + 0.43
    icon_cy = y + h * 0.50
    icon_fn(ax, icon_cx, icon_cy, icon_r, role_col)

    tx = x + 0.85
    ax.text(tx, y + h * 0.68, title, ha="left", va="center",
            fontsize=13.2, fontweight="bold", color=INK, zorder=6)
    ax.text(tx, y + h * 0.28, val_text, ha="left", va="center",
            fontsize=12.0, fontweight="bold", color=SUB, zorder=6)


def _hop_segment(x0, x1, y, hop_xs, r=0.16):
    """Horizontal line from x0 to x1 at height y with small upward semicircular hops at hop_xs."""
    pts = [(x0, y)]
    direction = -1.0 if x1 < x0 else 1.0
    ordered = sorted(hop_xs, reverse=(direction < 0))
    for hx in ordered:
        a = hx - direction * r
        b = hx + direction * r
        pts.append((a, y))
        thetas = np.linspace(np.pi, 0.0, 12) if direction > 0 else np.linspace(0.0, np.pi, 12)
        for th in thetas:
            pts.append((hx + r * np.cos(th), y + r * np.sin(th)))
        pts.append((b, y))
    pts.append((x1, y))
    return pts


def make_s06_loop_temp():
    """Slide 6: sizing-point (100 kW / 40 C) loop, wide 3.15:1 canvas, 10-85 C colour map (big-hall size)."""
    pk40 = LM["best"]["peak_40"]
    T_bat_in = pk40["T_bat_in"]
    T_bat_out = pk40["T_inv_in"]
    T_inv_out = pk40["T_inv_out"]
    T_mot_in = pk40["T_mot_in"]
    T_mot_out = pk40["T_mot_out"]
    T_rad_out = pk40["T_rad_out"]
    T_ch_out = pk40["T_ch_out"]

    # Wide aspect ratio matching PR6_talk.tex \pfig{\linewidth}{4.4cm} (14.2 x 4.4 cm = 3.23:1)
    # Big-hall layout: 8.2 x 2.61 in (was 9.6 x 3.05) so the slide places it at ~0.68x and card text reads ~8-9 pt
    fig = plt.figure(figsize=(8.2, 2.25), dpi=260)
    ax = fig.add_axes([0.004, 0.005, 0.992, 0.99])
    ax.set_xlim(0.0, 16.2)
    ax.set_ylim(0.0, 4.55)
    ax.axis("off")

    # Component boxes (x, y, w, h) — compact, big icons, part name + one value line
    b_bat = (0.10, 1.85, 2.38, 1.12)
    b_tnk = (2.75, 0.16, 2.02, 1.02)
    b_p1  = (5.25, 0.16, 2.55, 1.02)
    b_inv = (8.20, 0.16, 2.62, 1.02)
    b_p2  = (4.20, 3.36, 2.28, 1.06)
    b_mot = (7.20, 3.36, 2.46, 1.06)
    b_rad = (11.15, 3.36, 2.58, 1.06)
    b_ch  = (11.12, 1.38, 2.98, 1.10)

    mx, my = 10.42, 2.42
    suction_x = 3.76
    v1_branch_x = 8.70

    # --- Oil pipes (all coloured on 10-85 C scale) ---
    # 1. Battery out -> Tank (37.6 C)
    _draw_pipe(ax, [(1.28, 1.85), (1.28, 0.67), (2.75, 0.67)], T_bat_out,
               arrow_at=[(1, 0.68)])
    # 2. Tank -> P1 (37.6 C)
    _draw_pipe(ax, [(4.77, 0.67), (5.25, 0.67)], T_bat_out, arrow_at=[(0, 0.72)])
    # 3. Suction header -> P2 (37.6 C)
    _draw_pipe(ax, [(suction_x, 1.18), (suction_x, 3.89), (4.20, 3.89)], T_bat_out,
               arrow_at=[(0, 0.25), (0, 0.80)])
    # 4. P1 -> Inverter (37.6 C)
    _draw_pipe(ax, [(7.80, 0.67), (8.20, 0.67)], T_bat_out, arrow_at=[(0, 0.72)])
    # 5. P2 -> Motor (37.6 C)
    _draw_pipe(ax, [(6.48, 3.89), (7.20, 3.89)], T_mot_in, arrow_at=[(0, 0.72)])
    # 6. Motor -> Radiator (79.7 C)
    _draw_pipe(ax, [(9.66, 3.89), (11.15, 3.89)], T_mot_out, arrow_at=[(0, 0.76)])
    # 7. Radiator -> Merge (48.8 C)
    _draw_pipe(ax, [(12.44, 3.36), (12.44, 2.92), (mx, 2.92), (mx, my)], T_rad_out,
               arrow_at=[(1, 0.60)])
    # 8. Inverter -> Chiller (40.4 C)
    _draw_pipe(ax, [(10.77, 0.67), (12.70, 0.67), (12.70, 1.38)], T_inv_out,
               arrow_at=[(1, 0.68)])
    # 9. V1 -> Motor branch (0 L/min at sizing point, dashed grey)
    ax.plot([v1_branch_x, v1_branch_x], [1.18, 3.36], color="#8E9AA6", lw=2.3, ls=(0, (4, 3)), zorder=1.8)
    ax.annotate("", xy=(v1_branch_x, 3.34), xytext=(v1_branch_x, 2.96),
                arrowprops=dict(arrowstyle="-|>", color="#8E9AA6", lw=1.8), zorder=2.2)
    vy = 1.72
    ax.add_patch(Polygon([(v1_branch_x - 0.18, vy - 0.20), (v1_branch_x + 0.18, vy - 0.20), (v1_branch_x, vy)],
                         closed=True, facecolor="white", edgecolor=INK, lw=1.7, zorder=6))
    ax.add_patch(Polygon([(v1_branch_x - 0.18, vy + 0.20), (v1_branch_x + 0.18, vy + 0.20), (v1_branch_x, vy)],
                         closed=True, facecolor="white", edgecolor=INK, lw=1.7, zorder=6))
    ax.text(v1_branch_x - 0.28, vy, "V1 (x=0)", ha="right", va="center",
            fontsize=11.0, color=SUB, fontweight="bold", zorder=7)
    # 10. Chiller -> Merge (14.9 C)
    _draw_pipe(ax, [(11.12, 1.93), (mx, 1.93), (mx, my)], T_ch_out,
               arrow_at=[(0, 0.65)])
    # Merge dot
    ax.add_patch(Circle((mx, my), 0.13, facecolor=INK, edgecolor="white", lw=1.6, zorder=6.5))
    # 11. Merge -> Battery inlet (30.0 C, 18 L/min) with clean hops
    ret_pts = _hop_segment(mx, 2.48, my, [v1_branch_x, suction_x], r=0.16)
    _draw_pipe(ax, ret_pts, T_bat_in, arrow_at=[(len(ret_pts) - 2, 0.66)], zorder=3)

    # --- Separate R-1234yf Refrigerant Loop (purple, dashed) ---
    ref_box = FancyBboxPatch((14.32, 0.56), 1.80, 2.84,
                             boxstyle="round,pad=0.03,rounding_size=0.16",
                             facecolor=COL_REF, alpha=0.08, edgecolor=COL_REF, lw=2.2, ls="--", zorder=2)
    ax.add_patch(ref_box)
    ax.plot([14.10, 14.56, 14.56, 15.96, 15.96, 14.56, 14.56, 14.10],
            [2.24, 2.24, 2.86, 2.86, 1.06, 1.06, 1.66, 1.66],
            color=COL_REF, lw=2.4, ls="--", zorder=3)
    ax.annotate("", xy=(14.56, 2.74), xytext=(14.56, 2.38),
                arrowprops=dict(arrowstyle="-|>", color=COL_REF, lw=2.0), zorder=4)
    ax.annotate("", xy=(14.15, 1.66), xytext=(14.52, 1.66),
                arrowprops=dict(arrowstyle="-|>", color=COL_REF, lw=2.0), zorder=4)

    ax.text(15.22, 3.16, "R-1234yf", ha="center", va="center",
            fontsize=12.0, fontweight="bold", color=COL_REF, zorder=6)
    ax.text(15.22, 2.24, f"Comp.\n{pk40['W_comp']/1e3:.1f} kW",
            ha="center", va="center", fontsize=11.0, fontweight="bold", color=COL_REF,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor=COL_REF, lw=1.6), zorder=6)
    ax.text(15.22, 0.80, "own loop", ha="center", va="center", fontsize=10.5, style="italic",
            fontweight="bold", color=COL_REF, zorder=6)  # T_evap moved to the slide source line

    # --- Component cards: part name + one value line ---
    _draw_part_card(ax, *b_bat, "Battery", f"{pk40['Q_batt']/1e3:.2f} kW", COL_BATT, _draw_icon_battery)
    _draw_part_card(ax, *b_tnk, "Tank", "6 L", COL_OIL, _draw_icon_tank)
    _draw_part_card(ax, *b_p1,  "P1", f"{pk40['V_lpm']:.0f} L/min", COL_OIL, _draw_icon_pump)
    _draw_part_card(ax, *b_inv, "Inverter", f"{pk40['Q_inv']/1e3:.2f} kW", COL_INV, _draw_icon_inverter)
    _draw_part_card(ax, *b_p2,  "P2", f"{pk40['V_boost']:.0f} L/min", COL_OIL, _draw_icon_pump)
    _draw_part_card(ax, *b_mot, "Motor", f"{pk40['Q_mot']/1e3:.2f} kW", COL_MOT, _draw_icon_motor)
    _draw_part_card(ax, *b_rad, "Radiator", f"{pk40['Q_rad']/1e3:.2f} kW", COL_RAD, _draw_icon_radiator)
    _draw_part_card(ax, *b_ch,  "Chiller", f"{pk40['Q_ch']/1e3:.2f} kW", COL_REF, _draw_icon_chiller)

    # --- Key node temperature & flow pills ---
    _draw_temp_pill(ax, 1.28, 1.24, f"{T_bat_out:.1f} °C", T_bat_out, fontsize=11.4)
    _draw_temp_pill(ax, 10.40, 4.30, f"{T_mot_out:.1f} °C", T_mot_out, fontsize=11.8)
    _draw_temp_pill(ax, 11.45, 2.92, f"{T_rad_out:.1f} °C", T_rad_out, fontsize=11.4)
    _draw_temp_pill(ax, 12.70, 0.90, f"{T_inv_out:.1f} °C", T_inv_out, fontsize=11.0)
    _draw_temp_pill(ax, 10.42, 1.54, f"{T_ch_out:.1f} °C", T_ch_out, fontsize=11.8)
    _draw_temp_pill(ax, 6.24, 2.42, f"Mix: {T_bat_in:.1f} °C · 18 L/min", T_bat_in, fontsize=12.0)

    # Big hall: colour bar and "Sizing" note dropped (pills carry the numbers; sizing point is on the slide source line)

    path = os.path.join(OUT, "pr6_s06_loop_temp.png")
    fig.savefig(path, dpi=260, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("->", os.path.relpath(path, ROOT))


# ---------------------------------------------------------------------------
# 3. Slide 11: Three verdict tiles + 6-group open-items roadmap
# ---------------------------------------------------------------------------
def _draw_verdict_icon(ax, cx, cy, r, kind, col):
    """Simple crisp vector icons: check, bolt, flame."""
    ax.add_patch(Circle((cx, cy), r, facecolor=col, edgecolor="none", zorder=5))
    if kind == "check":
        ax.plot([cx - r * 0.44, cx - r * 0.10, cx + r * 0.48],
                [cy - r * 0.02, cy - r * 0.36, cy + r * 0.36],
                color="white", lw=3.6, solid_capstyle="round", solid_joinstyle="round", zorder=6)
    elif kind == "bolt":
        pts = [
            (cx + r * 0.10, cy + r * 0.56),
            (cx - r * 0.36, cy - r * 0.04),
            (cx + r * 0.04, cy - r * 0.04),
            (cx - r * 0.14, cy - r * 0.58),
            (cx + r * 0.38, cy + r * 0.08),
            (cx - r * 0.02, cy + r * 0.08),
        ]
        ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor="none", zorder=6))
    elif kind == "flame":
        # Stylized vector flame
        verts = [
            (cx, cy + r * 0.58),
            (cx + r * 0.48, cy + r * 0.12),
            (cx + r * 0.46, cy - r * 0.42),
            (cx, cy - r * 0.56),
            (cx - r * 0.46, cy - r * 0.42),
            (cx - r * 0.48, cy + r * 0.08),
            (cx - r * 0.12, cy + r * 0.28),
            (cx, cy + r * 0.58),
        ]
        codes = [
            Path.MOVETO,
            Path.CURVE4, Path.CURVE4, Path.CURVE4,
            Path.CURVE4, Path.CURVE4, Path.CURVE4,
            Path.CLOSEPOLY,
        ]
        ax.add_patch(PathPatch(Path(verts, codes), facecolor="white", edgecolor="none", zorder=6))
        # Inner teardrop cutout
        inner = Polygon([
            (cx, cy + r * 0.08),
            (cx + r * 0.17, cy - r * 0.24),
            (cx, cy - r * 0.40),
            (cx - r * 0.17, cy - r * 0.24),
        ], closed=True, facecolor=col, edgecolor="none", zorder=6.5)
        ax.add_patch(inner)


def make_s11_conclusion():
    """Slide 11 (big-hall layout): three verdict tiles + six open-item chips; detail in backup B21."""
    pk_int = SM["points"]["peak_40"]["integrated"]["aux"] / 1e3
    pk_sep = SM["points"]["peak_40"]["separate"]["aux"] / 1e3
    t_mot_int = LM["best"]["p150_40"]["T_mot_out"]
    t_mot_sep = SM["points"]["p150_40"]["separate"]["drive"]["T_mot_out"]

    fig = plt.figure(figsize=(6.9, 2.3), dpi=260)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0.0, 6.9)
    ax.set_ylim(0.0, 2.3)
    ax.axis("off")

    tiles = [
        ("check", COL_BATT, "All 6 cases close", "30 °C battery in"),
        ("bolt", COL_RISK, "Costs aux power", f"{pk_int:.1f} vs {pk_sep:.2f} kW"),
        ("flame", COL_MOT, "150 kW at 40 °C", f"motor {t_mot_int:.0f} vs {t_mot_sep:.0f}°"),
    ]
    tw, th, tgap, y_tile = 2.22, 0.98, 0.09, 1.28
    for i, (icon_kind, col, headline, sub1) in enumerate(tiles):
        xi = 0.03 + i * (tw + tgap)
        ax.add_patch(FancyBboxPatch((xi, y_tile), tw, th, boxstyle="round,pad=0.01,rounding_size=0.10",
                                    facecolor="white", edgecolor=col, lw=2.0, zorder=3))
        ax.add_patch(FancyBboxPatch((xi, y_tile), tw, th, boxstyle="round,pad=0.01,rounding_size=0.10",
                                    facecolor=col, alpha=0.07, edgecolor="none", zorder=3.1))
        _draw_verdict_icon(ax, xi + 0.22, y_tile + th / 2, 0.16, icon_kind, col)
        ax.text(xi + 0.44, y_tile + th * 0.68, headline, ha="left", va="center",
                fontsize=11.5, fontweight="bold", color=INK, zorder=6)
        ax.text(xi + 0.44, y_tile + th * 0.30, sub1, ha="left", va="center",
                fontsize=11.5, fontweight="bold", color=col, zorder=6)

    ax.text(0.03, 1.08, "Open before build:", ha="left", va="center", fontsize=12.5, fontweight="bold", color=INK)
    chips = [
        ("1 Supplier data", COL_INV), ("2 Charge inlet", COL_INV),
        ("3 Motor hot spot", COL_MOT), ("4 Inverter manifold", COL_MOT),
        ("5 Valve bench", COL_RISK), ("6 Fire & materials", COL_RISK),
    ]
    cw, cg, chh = 2.22, 0.09, 0.36
    for idx, (text, col) in enumerate(chips):
        xi = 0.03 + (idx % 3) * (cw + cg)
        yb = 0.50 - (idx // 3) * (chh + 0.08)
        ax.add_patch(FancyBboxPatch((xi, yb), cw, chh, boxstyle="round,pad=0.01,rounding_size=0.08",
                                    facecolor=col, alpha=0.12, edgecolor=col, lw=1.5, zorder=3))
        ax.text(xi + 0.10, yb + chh / 2, text, ha="left", va="center", fontsize=12, fontweight="bold", color=INK, zorder=6)

    path = os.path.join(OUT, "pr6_s11_conclusion.png")
    fig.savefig(path, dpi=260, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("->", os.path.relpath(path, ROOT))


def make_s11_conclusion_full():
    """Slide 11: three verdict tiles + 6-group open-items roadmap grouped as data / design / bench."""
    pk_int = SM["points"]["peak_40"]["integrated"]["aux"] / 1e3
    pk_sep = SM["points"]["peak_40"]["separate"]["aux"] / 1e3
    t_mot_int = LM["best"]["p150_40"]["T_mot_out"]
    t_mot_sep = SM["points"]["p150_40"]["separate"]["drive"]["T_mot_out"]

    fig = plt.figure(figsize=(13.6, 4.75), dpi=200)
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
    ax.set_xlim(0.0, 13.6)
    ax.set_ylim(0.0, 4.75)
    ax.axis("off")

    # --- Top row: 3 verdict tiles ---
    tiles = [
        (
            "check", COL_BATT,
            "Closes all 6 cases",
            "55–150 kW, 25 & 40 °C",
            "30 °C battery in · $T_j$ ≤ 100 °C\n(default models)",
        ),
        (
            "bolt", COL_RISK,
            "Costs auxiliary power",
            f"{pk_int:.1f} vs {pk_sep:.2f} kW (3.2× separate)",
            "+18 Wh/km at 120 km/h\n(chiller carries drive heat)",
        ),
        (
            "flame", COL_MOT,
            "Buys 150 kW at 40 °C",
            "Steady bound (55 kW batt. heat)",
            f"Motor oil {t_mot_int:.0f} °C vs {t_mot_sep:.0f} °C\n(separate exceeds 100 °C cap)",
        ),
    ]
    tw, th = 4.22, 1.80
    tgap = 0.27
    x0 = 0.20
    y_tile = 2.82

    for i, (icon_kind, col, headline, sub1, sub2) in enumerate(tiles):
        xi = x0 + i * (tw + tgap)
        ax.add_patch(FancyBboxPatch(
            (xi, y_tile), tw, th,
            boxstyle="round,pad=0.03,rounding_size=0.18",
            facecolor="white", edgecolor=col, lw=2.2, zorder=3,
        ))
        ax.add_patch(FancyBboxPatch(
            (xi, y_tile), tw, th,
            boxstyle="round,pad=0.03,rounding_size=0.18",
            facecolor=col, alpha=0.07, edgecolor="none", zorder=3.1,
        ))
        # Accent top bar inside tile
        ax.add_patch(FancyBboxPatch(
            (xi + 0.04, y_tile + th - 0.14), tw - 0.08, 0.10,
            boxstyle="round,pad=0.01,rounding_size=0.05",
            facecolor=col, edgecolor="none", zorder=4,
        ))
        _draw_verdict_icon(ax, xi + 0.56, y_tile + th - 0.58, 0.33, icon_kind, col)
        ax.text(xi + 1.06, y_tile + th - 0.48, headline, ha="left", va="center",
                fontsize=12.4, fontweight="bold", color=INK, zorder=6)
        ax.text(xi + 1.06, y_tile + th - 0.84, sub1, ha="left", va="center",
                fontsize=10.6, fontweight="bold", color=col, zorder=6)
        ax.text(xi + 0.24, y_tile + 0.40, sub2, ha="left", va="center",
                fontsize=10.2, color=SUB, linespacing=1.26, zorder=6)

    # --- Bottom section: Roadmap arrow of the 6 open groups (15_conclusion.tex) ---
    ax.text(0.20, 2.50, "Open items before build — six priority groups",
            ha="left", va="center", fontsize=12.0, fontweight="bold", color=INK)

    # 3 phase group banners: DATA (1-2), DESIGN (3-4), BENCH (5-6)
    groups = [
        ("DATA",   COL_INV,  0, 1),
        ("DESIGN", COL_MOT,  2, 3),
        ("BENCH",  COL_RISK, 4, 5),
    ]
    cw = 2.02
    cgap = 0.21
    rx0 = 0.20
    y_card = 0.16
    ch = 1.56

    for gname, gcol, i0, i1 in groups:
        gx0 = rx0 + i0 * (cw + cgap)
        gx1 = rx0 + i1 * (cw + cgap) + cw
        ax.add_patch(FancyBboxPatch(
            (gx0, 1.88), gx1 - gx0, 0.38,
            boxstyle="round,pad=0.02,rounding_size=0.10",
            facecolor=gcol, edgecolor="none", zorder=3,
        ))
        ax.text(0.5 * (gx0 + gx1), 2.07, gname, ha="center", va="center",
                fontsize=11.0, fontweight="bold", color="white", zorder=5)

    steps = [
        ("1", "Supplier\ndata", "Chiller oil rating,\npump, rad, motor\nmap, AM quotes", COL_INV),
        ("2", "Charge &\nbatt. inlet", "4.8 C heat, thin 0.2 K\nmargin, header cross-\nflow, 662 A & valves", COL_INV),
        ("3", "Motor\nhot spot", "Winding thermal\nmodel beyond\n60 s rating", COL_MOT),
        ("4", "Manifold &\npkg split", "3-D inv. manifold,\ninsulated Cu\nhigh/low split", COL_MOT),
        ("5", "Bench valves\n& failures", "P2 check/relief,\nP1 iso valve,\nsingle-fault tests", COL_RISK),
        ("6", "Materials &\nfire safety", "Elastomers, moisture,\n~48 L oil fire &\nvent-gas safety", COL_RISK),
    ]

    for idx, (num, title, detail, col) in enumerate(steps):
        xi = rx0 + idx * (cw + cgap)
        ax.add_patch(FancyBboxPatch(
            (xi, y_card), cw, ch,
            boxstyle="round,pad=0.02,rounding_size=0.14",
            facecolor="white", edgecolor=col, lw=1.8, zorder=3,
        ))
        ax.add_patch(FancyBboxPatch(
            (xi, y_card), cw, ch,
            boxstyle="round,pad=0.02,rounding_size=0.14",
            facecolor=col, alpha=0.05, edgecolor="none", zorder=3.1,
        ))
        # Number circle badge
        ax.add_patch(Circle((xi + 0.28, y_card + ch - 0.30), 0.18,
                            facecolor=col, edgecolor="none", zorder=5))
        ax.text(xi + 0.28, y_card + ch - 0.30, num, ha="center", va="center",
                fontsize=10.2, fontweight="bold", color="white", zorder=6)
        ax.text(xi + 0.54, y_card + ch - 0.32, title, ha="left", va="center",
                fontsize=10.2, fontweight="bold", color=INK, linespacing=1.10, zorder=6)
        ax.text(xi + 0.14, y_card + 0.52, detail, ha="left", va="center",
                fontsize=9.4, color=SUB, linespacing=1.22, zorder=6)

        # Connecting arrow to next step
        if idx < len(steps) - 1:
            ax.annotate(
                "", xy=(xi + cw + cgap - 0.01, y_card + ch * 0.50),
                xytext=(xi + cw + 0.03, y_card + ch * 0.50),
                arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.30",
                                facecolor=SUB, edgecolor=SUB, lw=1.6),
                zorder=6,
            )

    path = os.path.join(OUT, "pr6_s11_conclusion_full.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print("->", os.path.relpath(path, ROOT))


def main():
    check_numbers()
    make_title_hero()
    make_s06_loop_temp()
    make_s11_conclusion()
    make_s11_conclusion_full()


if __name__ == "__main__":
    main()
