"""Quicklook of the packaged cutouts with the Eos 10% H2 contour overlaid."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS

PACK = Path(__file__).resolve().parent.parent
d = PACK / "data" / "cutouts"
h2 = fits.open(d / "eos_fims_h2_f03c.fits")[0]
w = WCS(h2.header)
ol = np.loadtxt(d / "eos_contour_10pct_lb.txt")
maps = [("FIMS H$_2$ ratio f03c [%]", h2.data, "viridis"),
        (("ROSAT R12 (1/4 keV) [$10^{-6}$ c/s/arcmin$^2$]", fits.getdata(d / "eos_rosat_R12.fits"), "magma")
         if (d / "eos_rosat_R12.fits").exists() else
         ("ROSAT R2 (1/4 keV) [$10^{-6}$ c/s/arcmin$^2$]", fits.getdata(d / "eos_rosat_R2.fits"), "magma")),
        ("ROSAT R4+R5 (3/4 keV)", fits.getdata(d / "eos_rosat_R4.fits") + fits.getdata(d / "eos_rosat_R5.fits"), "magma"),
        ("Planck $A_V$ [mag]", fits.getdata(d / "eos_planck_av.fits"), "cividis")]
if (d / "eos_halpha_wham.fits").exists():
    maps.insert(1, (r"WHAM H$\alpha$ [R]", fits.getdata(d / "eos_halpha_wham.fits"), "inferno"))
fig = plt.figure(figsize=(4.5 * len(maps), 4.6))
for i, (t, a, c) in enumerate(maps):
    ax = fig.add_subplot(1, len(maps), i + 1, projection=w)
    lo, hi = np.nanpercentile(a, [1, 99])
    im = ax.imshow(a, origin="lower", cmap=c, vmin=lo, vmax=hi)
    ax.plot(ol[:, 0], ol[:, 1], color="cyan", lw=1.5, transform=ax.get_transform("galactic"))
    ax.set_title(t, fontsize=10)
    ax.coords[0].set_axislabel("Galactic $l$")
    ax.coords[1].set_axislabel("Galactic $b$")
    plt.colorbar(im, ax=ax, fraction=0.046)
plt.tight_layout()
plt.savefig(PACK / "figures" / "quicklook_local_data.png", dpi=100)
