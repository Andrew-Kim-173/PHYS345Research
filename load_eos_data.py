"""Helper for loading the Eos student data pack.

Every map in data/cutouts/ is on the SAME Galactic grid (l = 15..55 deg,
b = 32..72 deg, 0.25 deg pixels, 160 x 160), so you can add, divide and
compare them pixel by pixel. No reprojection is needed for these files.

    from load_eos_data import load, eos_outline
    h2, wcs = load("fims_h2_f03c")
    xray, _ = load("rosat_R2")
    mask, _ = load("mask_h2_10pct")   # 0 outside, 1 cloud edge ring, 2 cloud core
    l, b = eos_outline()              # Eos boundary, for plotting

    ax = plt.subplot(projection=wcs)
    ax.imshow(xray, origin="lower")
    ax.plot(l, b, color="cyan", transform=ax.get_transform("galactic"))
"""
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

CUTOUTS = Path(__file__).resolve().parent / "data" / "cutouts"


def load(name):
    """Return (data, wcs) for data/cutouts/eos_<name>.fits."""
    path = CUTOUTS / f"eos_{name}.fits"
    with fits.open(path) as hdul:
        return hdul[0].data.astype(float), WCS(hdul[0].header)


def eos_outline():
    """Return the (l, b) vertices in degrees of the Eos 10% FIMS H2 contour."""
    lb = np.loadtxt(CUTOUTS / "eos_contour_10pct_lb.txt")
    return lb[:, 0], lb[:, 1]


def available():
    """Names you can pass to load(). (The all-sky HEALPix masks are read with
    healpy.read_map instead; see GETTING_STARTED.md.)"""
    return sorted(p.stem.removeprefix("eos_") for p in CUTOUTS.glob("eos_*.fits")
                  if "healpix" not in p.stem)
