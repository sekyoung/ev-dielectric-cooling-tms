"""Figure of the gyroid lattice F (report Sec. 7.4, PR1): what the new geometry looks like.

(a) isometric view of a block of the graded lattice as published (F-1: cell 1.6 mm, porosity 0.5 at the base -> 0.8 at
    the top, 4 mm tall) on its Cu base, rendered from the same level set as the CFD STL (tools/phase1/inverter/cfd_case_F.py):
    sin X cos Y + sin Y cos Z + sin Z cos X = c(phi(z)), solid where f > c, c(phi) = phi-quantile of f.
(b) horizontal sections at the base (phi 0.5) and near the top (phi 0.8): solid Cu vs coolant.
(c) base-layer section of F-1 (cell 1.6 mm) and F-2 (cell 2.5 mm) coloured by the local opening (twice the distance to the
    nearest wall, 2-D section), with the largest sphere that can pass the 3-D lattice (calc/phase1/inverter_deprecated/tpms_check.py: 0.65 / 1.02 mm).
Writes figs/phase1/inverter_deprecated/fig_gyroid.png. Run: .venv/bin/python tools/phase1/inverter_deprecated/make_gyroid_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, LightSource
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy import ndimage
from skimage import measure

ROOT = projpaths.ROOT
CU, FL = "#c87533", "#dbe9f6"
x_ = np.linspace(0, 2 * np.pi, 96, endpoint=False)
X, Y, Z = np.meshgrid(x_, x_, x_, indexing="ij")
FS = np.sort((np.sin(X) * np.cos(Y) + np.sin(Y) * np.cos(Z) + np.sin(Z) * np.cos(X)).ravel())
c_of = lambda phi: np.interp(phi, np.linspace(0, 1, FS.size), FS)


def gyro(x, y, z, a):
    k = 2 * np.pi / a
    return np.sin(k * x) * np.cos(k * y) + np.sin(k * y) * np.cos(k * z) + np.sin(k * z) * np.cos(k * x)


fig = plt.figure(figsize=(15, 5.4))
# (a) isometric block: 4 x 2.5 cells (6.4 x 4.0 mm), 4 mm tall, on a 0.6 mm base
a, H, Lx, Ly, n = 1.6, 4.0, 6.4, 4.0, 22
d = a / n
gx, gy, gz = np.arange(-d, Lx + 2 * d, d), np.arange(-d, Ly + 2 * d, d), np.arange(-d, H + 2 * d, d)
GX, GY, GZ = np.meshgrid(gx, gy, gz, indexing="ij")
g = gyro(GX, GY, GZ, a) - c_of(0.5 + 0.3 * np.clip(GZ / H, 0, 1))
box = np.minimum.reduce([GX, Lx - GX, GY, Ly - GY, GZ, H - GZ])
g = np.minimum(g, box / d)
g[np.abs(g) < 1e-3] = 1e-3
v, f, nrm, _ = measure.marching_cubes(g, 0.0, spacing=(d, d, d))
v += np.array([gx[0], gy[0], gz[0]])
ax = fig.add_subplot(1, 3, 1, projection="3d")
tri = v[f]
fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
light = np.array([-0.5, -0.8, 0.9]); light /= np.linalg.norm(light)
shade = 0.35 + 0.65 * np.clip(np.abs(fn @ light), 0, 1)
base_rgb = np.array(matplotlib.colors.to_rgb(CU))
cols = np.clip(base_rgb[None, :] * shade[:, None], 0, 1)
ax.add_collection3d(Poly3DCollection(tri, facecolors=cols, edgecolors="none", linewidths=0))
# base plate (Cu spreader, 0.6 mm drawn)
bx = [[(0, 0, -0.6), (Lx, 0, -0.6), (Lx, Ly, -0.6), (0, Ly, -0.6)], [(0, 0, 0), (Lx, 0, 0), (Lx, Ly, 0), (0, Ly, 0)],
      [(0, 0, -0.6), (Lx, 0, -0.6), (Lx, 0, 0), (0, 0, 0)], [(0, 0, -0.6), (0, Ly, -0.6), (0, Ly, 0), (0, 0, 0)]]
ax.add_collection3d(Poly3DCollection(bx, facecolors=["#9c5a26"] * 4, edgecolors="#333333", linewidths=0.4))
ax.quiver(-1.8, Ly / 2, 2.0, 1.6, 0, 0, color="#1f6fb4", linewidth=2, arrow_length_ratio=0.35)
ax.text(-2.0, Ly / 2, 2.6, "coolant", color="#1f6fb4", fontsize=8)
ax.text(Lx + 0.3, 0, H, "φ 0.8", fontsize=8); ax.text(Lx + 0.3, 0, 0.2, "φ 0.5", fontsize=8)
ax.text(Lx / 2, -0.8, -1.4, "heated base (dies above, on package E)", fontsize=7.5, ha="center")
ax.set_xlim(-2, Lx + 0.5); ax.set_ylim(-0.5, Ly + 0.5); ax.set_zlim(-0.8, H + 0.3)
ax.set_box_aspect((Lx + 2.5, Ly + 1.0, H + 1.1))
ax.view_init(elev=24, azim=-58)
ax.set_axis_off()
ax.set_title("(a) graded gyroid lattice F-1 (cell 1.6 mm, 4 mm tall)", fontsize=10, loc="left")

# (b) horizontal sections at the base and near the top
for k, (zz, phi, lab) in enumerate(((0.05, 0.5, "base, φ = 0.5"), (3.95, 0.8, "top, φ = 0.8"))):
    axb = fig.add_axes([0.38 + 0.15 * k, 0.53, 0.14, 0.36])
    xs = np.linspace(0, 4 * a, 400)
    XX, YY = np.meshgrid(xs, xs, indexing="ij")
    solid = gyro(XX, YY, zz, a) > c_of(phi)
    axb.imshow(solid.T, origin="lower", extent=(0, 4 * a, 0, 4 * a), cmap=ListedColormap([FL, CU]), interpolation="nearest")
    axb.set_title(f"(b) section at the {lab}", fontsize=8.5, loc="left")
    axb.set_xticks([0, a, 2 * a, 3 * a, 4 * a]); axb.set_yticks([0, a, 2 * a, 3 * a, 4 * a])
    axb.tick_params(labelsize=6.5)
fig.text(0.38, 0.40, "orange = Cu, blue = coolant (axes in mm); the solid thins upward so more flow passes the top\n"
         "(Kemerli et al. 2025: graded porosity routes the flow; same flow per width as design A)", fontsize=7.5)

# (c) base-layer openings, F-1 vs F-2 (same physical window)
for k, (aa, dpass, lab) in enumerate(((1.6, 0.65, "F-1, cell 1.6 mm"), (2.5, 1.02, "F-2, cell 2.5 mm"))):
    axc = fig.add_axes([0.70 + 0.15 * k, 0.17, 0.14, 0.62])
    xs = np.linspace(0, 6.0, 500)
    XX, YY = np.meshgrid(xs, xs, indexing="ij")
    fluid = gyro(XX, YY, 0.05, aa) <= c_of(0.5)
    dist = ndimage.distance_transform_edt(fluid) * (xs[1] - xs[0])
    opening = np.where(fluid, 2 * dist, np.nan)
    im = axc.imshow(opening.T, origin="lower", extent=(0, 6, 0, 6), cmap="Blues", vmin=0, vmax=1.6)
    if np.nanmax(opening) >= 1.0:
        axc.contour(xs, xs, np.nan_to_num(opening).T, levels=[1.0], colors="#c62828", linewidths=0.9, linestyles="--")
    axc.imshow(np.where(fluid, np.nan, 1).T, origin="lower", extent=(0, 6, 0, 6), cmap=ListedColormap([CU]))
    ok = dpass >= 1.0
    axc.set_title(f"(c) {lab}\nlargest passing sphere {dpass:.2f} mm {'✓' if ok else '✗'}",
                  fontsize=8.5, loc="left", color=("#2e7d32" if ok else "#c62828"))
    axc.tick_params(labelsize=6.5); axc.set_xlabel("mm", fontsize=7)
cb = fig.colorbar(im, cax=fig.add_axes([0.70, 0.08, 0.29, 0.025]), orientation="horizontal")
cb.set_label("local opening in the base section [mm] (2 × distance to the nearest wall); red dashed: 1 mm (DOE particle)", fontsize=7.5)
cb.ax.tick_params(labelsize=7)
fig.suptitle("Gyroid TPMS lattice (candidate F): geometry, grading and the 1 mm particle rule", fontsize=12, weight="bold", y=0.98)
fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter_deprecated", "fig_gyroid.png"), dpi=200, bbox_inches="tight")
print("wrote figs/phase1/inverter_deprecated/fig_gyroid.png")
