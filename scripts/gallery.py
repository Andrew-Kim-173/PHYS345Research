"""One-page gallery of every 2D map in data/cutouts/, each with the Eos outline."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

PACK = Path(__file__).resolve().parent.parent
D = PACK / "data" / "cutouts"

# (file stem, title, colormap, log scale?)
PANELS = [
    ("fims_h2_f03c", r"FIMS H$_2$/FUV ratio [%]  (f03c)", "viridis", False),
    ("fims_h2_intensity_f03a", r"FIMS H$_2$ intensity [LU]  (f03a)", "viridis", False),
    ("mask_h2_10pct", "Eos mask (1 edge, 2 core)", "Greys", False),
    ("halpha_wham", r"WHAM H$\alpha$ [R]", "inferno", False),
    ("halpha_finkbeiner", r"Finkbeiner H$\alpha$ [R]", "inferno", False),
    ("jo17_halpha_dustcorr_f06b", r"H$\alpha$ dust-corrected [R]  (f06b)", "inferno", False),
    ("rosat_R12", r"ROSAT R12, 1/4 keV [$10^{-6}$ c/s/arcmin$^2$]", "magma", False),
    ("rosat_R1", "ROSAT R1", "magma", False),
    ("rosat_R2", "ROSAT R2", "magma", False),
    ("rosat_R4", "ROSAT R4 (3/4 keV)", "magma", False),
    ("rosat_R5", "ROSAT R5 (3/4 keV)", "magma", False),
    ("jo19_ovi_f04c", "O VI [LU]  (Jo+19 f04c)", "plasma", False),
    ("jo19_civ_f04a", "C IV [LU]  (Jo+19 f04a)", "plasma", False),
    ("jo19_temperature_f09", r"T from O VI/C IV [$10^5$ K]  (f09)", "plasma", False),
    ("jo17_iuv_f10", r"FUV field $I_{UV}$ [Draine]  (f10)", "cividis", False),
    ("planck_av", r"Planck $A_V$ [mag]", "cividis", False),
    ("jo17_ebv_f04a", "E(B-V) [mag]  (f04a)", "cividis", False),
    ("jo17_nhi_f04b", r"N(HI) [cm$^{-2}$]  (f04b)", "cividis", False),
    ("jo17_fh2_f14a", r"$f_{H_2}$ (fraction)  (f14a)", "cividis", False),
    ("co_mom0_m2_p2kms", r"CO, $-2$ to $+2$ km/s [K m/s]", "cividis", False),
]

outline = np.loadtxt(D / "eos_contour_10pct_lb.txt")
panels = [p for p in PANELS if (D / f"eos_{p[0]}.fits").exists()]
ncol = 4
nrow = int(np.ceil(len(panels) / ncol))
fig = plt.figure(figsize=(4.4 * ncol, 3.9 * nrow))
for i, (stem, title, cmap, log) in enumerate(panels):
    with fits.open(D / f"eos_{stem}.fits") as h:
        data, wcs = h[0].data.astype(float), WCS(h[0].header)
    if log:
        data = np.log10(np.where(data > 0, data, np.nan))
    ax = fig.add_subplot(nrow, ncol, i + 1, projection=wcs)
    lo, hi = np.nanpercentile(data, [1, 99])
    im = ax.imshow(data, origin="lower", cmap=cmap, vmin=lo, vmax=hi)
    ax.plot(outline[:, 0], outline[:, 1], color="cyan", lw=1.0,
            transform=ax.get_transform("galactic"))
    ax.set_title(title, fontsize=9)
    ax.coords[0].set_axislabel("$l$", fontsize=8)
    ax.coords[1].set_axislabel("$b$", fontsize=8)
    ax.coords[0].set_ticklabel(size=7)
    ax.coords[1].set_ticklabel(size=7)
    cb = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
    cb.ax.tick_params(labelsize=7)
fig.suptitle("Eos student data pack: all maps on the common grid (cyan = Eos 10% H$_2$ contour)",
             fontsize=12)
plt.tight_layout(rect=[0, 0, 1, 0.98])
out = PACK / "figures" / "gallery_all_maps.png"
plt.savefig(out, dpi=90)
print("wrote", out)
