"""Build the student data pack for the Eos Halpha / X-ray excitation project.

Reprojects the all-sky / regional maps in ../../eos-data onto ONE common
Galactic plate-carree (CAR) grid covering the Eos cloud, so students can do
pixel-by-pixel ratios without first having to learn HEALPix.

Grid: l = 15..55 deg, b = 32..72 deg, 0.25 deg pixels (160 x 160).
This contains the region used in the Eos paper figures (l~17.5-52, b~35-70)
and the HI4PI/ROHSA field (centered l=35, b=50).

Run:  python build_cutouts.py  (from anywhere; paths are relative to this file)
"""
from pathlib import Path
import shutil

import healpy as hp
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from reproject import reproject_from_healpix, reproject_interp

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
SRC = PACK.parent.parent / "eos-data"
OUT = PACK / "data" / "cutouts"
RAW = PACK / "data" / "healpix_allsky"
OUT.mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)

L0, L1, B0, B1, PIX = 15.0, 55.0, 32.0, 72.0, 0.25
NX, NY = int(round((L1 - L0) / PIX)), int(round((B1 - B0) / PIX))


def target_header():
    w = WCS(naxis=2)
    w.wcs.ctype = ["GLON-CAR", "GLAT-CAR"]
    w.wcs.cunit = ["deg", "deg"]
    w.wcs.cdelt = [-PIX, PIX]  # l increases to the left, astronomical convention
    w.wcs.crval = [(L0 + L1) / 2, 0.0]  # CAR with CRVAL2=0 -> exactly regular in b
    w.wcs.crpix = [NX / 2 + 0.5, (0.0 - B0) / PIX + 0.5]
    h = w.to_header()
    h["NAXIS"] = 2
    h["NAXIS1"] = NX
    h["NAXIS2"] = NY
    return h


HDR = target_header()


def healpix_map(path, field=0):
    m = hp.read_map(path, field=field, nest=False, dtype=np.float64)  # converts NESTED files to RING
    m = np.where((m < -1e30) | ~np.isfinite(m), np.nan, m)
    return m


def write(name, data, bunit, comments, source):
    h = HDR.copy()
    h["BUNIT"] = bunit
    h["ORIGIN"] = "Eos student pack (build_cutouts.py)"
    h["SRCFILE"] = source[-68:]
    for c in comments:
        h.add_comment(c)
    fits.PrimaryHDU(data.astype(np.float32), h).writeto(OUT / name, overwrite=True)
    print(f"wrote {name}: finite={np.isfinite(data).mean():.0%} "
          f"range={np.nanmin(data):.4g}..{np.nanmax(data):.4g} [{bunit}]")


def from_healpix(path, field=0):
    m = healpix_map(path, field)
    arr, _ = reproject_from_healpix((m, "galactic"), HDR, shape_out=(NY, NX),
                                    nested=False, order="bilinear")
    return arr


# --- FIMS/SPEAR (HEALPix nside=64, ~0.9 deg pixels, partial sky) -------------
fims_notes = {
    "UV_H2/f03c.fits": "H2 fluorescence 'UV H2 ratio' map used for Eos contours in the original notebooks",
}
for sub in ["UV_H2", "OVI"]:
    (RAW / "FIMS_SPEAR" / sub).mkdir(parents=True, exist_ok=True)
    for f in sorted((SRC / "FIMS_SPEAR" / sub).glob("*.fits")):
        shutil.copy2(f, RAW / "FIMS_SPEAR" / sub / f.name)

write("eos_fims_h2_f03c.fits",
      from_healpix(SRC / "FIMS_SPEAR/UV_H2/f03c.fits"),
      "%",
      ["FIMS/SPEAR ratio of H2 fluorescence to total FUV intensity, in percent",
       "(Jo et al. 2017 ApJS Fig 3c, arXiv:1707.04992). HEALPix nside 64,",
       "resampled bilinearly; native resolution ~0.9 deg, so 0.25 deg pixels",
       "are oversampled. Treat ~4x4 pixels as one independent sample."],
      "FIMS_SPEAR/UV_H2/f03c.fits")

# --- ROSAT RASS diffuse background (Snowden+1997), HEALPix nside 512 ----------
for band, desc in [("R2", "R2 (part of 1/4 keV band; R12 = R1+R2)"),
                   ("R4", "R4 (part of 3/4 keV band; R45 = R4+R5)"),
                   ("R5", "R5 (part of 3/4 keV band)")]:
    src = SRC / "xray" / f"RASS_SXRB_{band}.fits"
    shutil.copy2(src, RAW / src.name)
    write(f"eos_rosat_{band}.fits", from_healpix(src, field=0),
          "1e-6 counts/s/arcmin^2",
          [f"ROSAT All-Sky Survey diffuse X-ray background, band {desc}",
           "Snowden et al. 1997 ApJ 485, 125. HEALPix nside 512 (~7 arcmin)."],
          src.name)
    write(f"eos_rosat_{band}_err.fits", from_healpix(src, field=1),
          "1e-6 counts/s/arcmin^2", [f"Uncertainty of ROSAT band {band}"], src.name)

# --- Planck dust extinction (DL07 model), HEALPix nside 2048 ------------------
write("eos_planck_av.fits",
      from_healpix(SRC / "Planck/COM_CompMap_Dust-DL07-AvMaps_2048_R2.00.fits", field=0),
      "mag",
      ["Planck 2015 R2.00 DL07 dust-model A_V (column AV_DL)",
       "Planck Collaboration 2016 A&A 596, A109. Good tracer of total gas column."],
      "COM_CompMap_Dust-DL07-AvMaps_2048_R2.00.fits")

# --- CO (Dame-style CAR map) --------------------------------------------------
for fname, tag in [("mom0.fits", "co_mom0"), ("moment_0_-2_2kms.fits", "co_mom0_m2_p2kms")]:
    with fits.open(SRC / "CO" / fname) as h:
        arr, _ = reproject_interp((h[0].data, h[0].header), HDR, shape_out=(NY, NX))
        write(f"eos_{tag}.fits", arr, h[0].header.get("BUNIT", ""),
              [f"CO(1-0) integrated intensity, from eos-data/CO/{fname}"], fname)

# --- HI4PI ROHSA phase-separated cubes: copy unchanged ------------------------
for f in ["EOS_CNM_HI4PI_ROHSA.fits", "EOS_WNM_HI4PI_ROHSA.fits"]:
    shutil.copy2(SRC / f, OUT / f)
    print("copied", f)

print("done ->", OUT)

# --- Eos cloud boundary: reuse the existing eos-data pipeline recipe ----------
# Largest closed 10% loop of the FIMS f03c UV-H2 ratio map, as in the Eos
# notebooks (see eos-data/pipeline/eos_contour.py for the full rationale).
import sys
sys.path.insert(0, str(SRC))
from pipeline import eos_contour  # noqa: E402
from scipy.ndimage import binary_erosion  # noqa: E402

w = WCS(HDR)
l_mids = w.pixel_to_world_values(np.arange(NX), np.zeros(NX))[0]
b_mids = w.pixel_to_world_values(np.zeros(NY), np.arange(NY))[1]
mask_lb = eos_contour.eos_cloud_mask(l_mids, b_mids, level=10.0,
                                     uv_ratio_path=SRC / "FIMS_SPEAR/UV_H2/f03c.fits")
mask = mask_lb.T  # (n_l, n_b) -> (ny, nx) image order
core = binary_erosion(mask, iterations=8)  # 8 px = 2 deg
ring = mask & ~core
img = np.zeros(mask.shape, np.int16)
img[ring] = 1
img[core] = 2
h = HDR.copy()
h["BUNIT"] = ""
h.add_comment("Eos cloud mask from the 10% contour of FIMS f03c (UV H2 ratio map)")
h.add_comment("0 = outside, 1 = inner edge ring (2 deg wide), 2 = cloud core")
h.add_comment("Built with eos-data/pipeline/eos_contour.eos_cloud_mask")
fits.PrimaryHDU(img, h).writeto(OUT / "eos_mask_h2_10pct.fits", overwrite=True)
print(f"wrote eos_mask_h2_10pct.fits: inside={mask.sum()} px (core {core.sum()}, edge ring {ring.sum()})")

# the contour outline itself, as (l, b) in degrees, for overplotting
cs = eos_contour._contour_levels_and_grid(healpix_map(SRC / "FIMS_SPEAR/UV_H2/f03c.fits"))
segs = cs.allsegs[list(cs.levels).index(10.0)]
inbox = [p for p in segs if (((p[:, 0] > L0) & (p[:, 0] < L1) & (p[:, 1] > B0) & (p[:, 1] < B1)).mean() > 0.5)]
outline = max(inbox, key=len)
np.savetxt(OUT / "eos_contour_10pct_lb.txt", outline, fmt="%.4f",
           header="Eos cloud boundary: 10% contour of FIMS f03c. Columns: l_deg b_deg (Galactic)")
print("wrote eos_contour_10pct_lb.txt:", len(outline), "vertices")

# --- Online datasets (only if scripts/fetch_online_data.py has been run) ------
fink = RAW / "lambda_halpha_fwhm06_0512.fits"
if fink.exists():
    write("eos_halpha_finkbeiner.fits", from_healpix(fink), "R",
          ["Finkbeiner 2003 ApJS 146, 407 composite Halpha (WHAM+VTSS+SHASSA)",
           "LAMBDA lambda_halpha_fwhm06_0512.fits, 6 arcmin FWHM, units Rayleigh.",
           "Not corrected for dust extinction."], fink.name)
    ferr = RAW / "lambda_halpha_error_fwhm06_0512.fits"
    if ferr.exists():
        write("eos_halpha_finkbeiner_err.fits", from_healpix(ferr), "R",
              ["Uncertainty of the Finkbeiner 2003 Halpha map"], ferr.name)
else:
    print("skip Halpha (Finkbeiner): run scripts/fetch_online_data.py first")

wham = RAW / "lambda_WHAM_1_256.fits"
if wham.exists():
    write("eos_halpha_wham.fits", from_healpix(wham), "R",
          ["WHAM-SS DR1 (Haffner+2016) Halpha integrated -80..+80 km/s",
           "CADE HEALPix version from LAMBDA (lambda_WHAM_1_256.fits), 1 deg beam.",
           "Units Rayleigh (file TUNIT1 = Rayleighs); agrees with Finkbeiner to 1%."], wham.name)
else:
    print("skip Halpha (WHAM): run scripts/fetch_online_data.py first")

r1 = RAW / "skyview_rass_R1_eos.fits"
if r1.exists():
    with fits.open(r1) as h:
        arr, _ = reproject_interp((h[0].data, h[0].header), HDR, shape_out=(NY, NX))
        if np.isfinite(arr).mean() < 0.99:
            raise SystemExit(f"{r1.name} does not cover the Eos grid ({np.isfinite(arr).mean():.0%} "
                             "coverage). Delete it and rerun scripts/fetch_online_data.py.")
        bunit = h[0].header.get("BUNIT", "")
        survey = h[0].header.get("SVSURVEY", "SkyView RASS band 1")
    write("eos_rosat_R1.fits", arr, bunit or "check: expected 1e-6 counts/s/arcmin^2",
          [f"ROSAT R1 band from SkyView survey '{survey}'",
           "R12 = R1 + R2 is the standard 1/4 keV band (Snowden+1997)."], r1.name)
    r2 = fits.getdata(OUT / "eos_rosat_R2.fits").astype(float)
    ratio = np.nanmedian(arr) / np.nanmedian(r2)
    print(f"sanity: median R1/R2 = {ratio:.2f} (Snowden maps: expect roughly 0.5-1.5; "
          "if wildly off, the SkyView units differ)")
    write("eos_rosat_R12.fits", arr + r2, "1e-6 counts/s/arcmin^2",
          ["ROSAT 1/4 keV band R12 = R1 + R2 (Snowden+1997)"], "R1 + R2")
else:
    print("skip ROSAT R1/R12: run scripts/fetch_online_data.py first")

# --- Other FIMS/SPEAR products, labelled from Jo et al. 2017 ApJS --------------
# File names are figure panels of Jo et al. 2017 (arXiv:1707.04992,
# doi:10.3847/1538-4365/aa8091). All HEALPix nside 64; the maps are
# adaptively smoothed (median radius ~5 deg, see f03d).
JO17 = "Jo et al. 2017 ApJS (arXiv:1707.04992)"
fims_products = [
    ("UV_H2/f03a.fits", "fims_h2_intensity_f03a", "LU",
     "FUV H2 fluorescence intensity (Jo+2017 Fig 3a); LU = photons/cm2/s/sr"),
    ("UV_H2/f04a.fits", "jo17_ebv_f04a", "mag",
     "E(B-V) from Schlegel+1998, at FIMS resolution (Jo+2017 Fig 4a)"),
    ("UV_H2/f04b.fits", "jo17_nhi_f04b", "cm-2",
     "N(HI) composite, LAB + Dickey&Lockman, at FIMS resolution (Jo+2017 Fig 4b)"),
    ("UV_H2/f04c.fits", "jo17_halpha_f04c", "R",
     "Finkbeiner 2003 Halpha at FIMS resolution (Jo+2017 Fig 4c)"),
    ("UV_H2/f06b.fits", "jo17_halpha_dustcorr_f06b", "R",
     "Halpha corrected for dust extinction (Jo+2017 Fig 6b)"),
    ("UV_H2/f14a.fits", "jo17_fh2_f14a", "",
     "Molecular fraction fH2 = 2N(H2)/[2N(H2)+N(HI)], as a fraction (Jo+2017 Fig 14a)"),
]
for src, tag, unit, desc in fims_products:
    write(f"eos_{tag}.fits", from_healpix(SRC / "FIMS_SPEAR" / src), unit,
          [desc, JO17, "HEALPix nside 64 (~0.9 deg pixels), adaptively smoothed"],
          "FIMS_SPEAR/" + src)

iuv = SRC / "H4PI" / "f10.fits"
if iuv.exists():
    write("eos_jo17_iuv_f10.fits", from_healpix(iuv), "Draine field",
          ["Effective FUV radiation field I_UV relative to the Draine (1978) field",
           "(Jo+2017 Fig 10); linear values, quantized in 0.1 dex steps", JO17],
          "H4PI/f10.fits")

# Jo+2017 panels that live in eos-data/H4PI rather than FIMS_SPEAR/UV_H2
for name in ["f03d.fits", "f10.fits", "f15a.fits"]:
    if (SRC / "H4PI" / name).exists():
        shutil.copy2(SRC / "H4PI" / name, RAW / "FIMS_SPEAR" / "UV_H2" / name)
        print("copied H4PI/" + name, "-> healpix_allsky/FIMS_SPEAR/UV_H2/")

# --- FIMS/SPEAR hot-gas lines, labelled from Jo et al. 2019 ApJS --------------
# eos-data/FIMS_SPEAR/OVI/ files are figure panels of Jo et al. 2019,
# "Global distribution of far-ultraviolet emissions from highly ionized gas in
# the Milky Way" (arXiv:1905.07823, doi:10.3847/1538-4365/ab22ae).
# NB: despite the folder name, f04a is the C IV map (Fig 4a). Its sky coverage
# differs from the O VI kernel map f04d, and its b>60 mean (4800 +- 1140 LU)
# matches the paper's C IV value (5206 +- 1109) better than O VI's (4127 +- 1416).
JO19 = "Jo et al. 2019 ApJS (arXiv:1905.07823)"
write("eos_jo19_civ_f04a.fits", from_healpix(SRC / "FIMS_SPEAR/OVI/f04a.fits"), "LU",
      ["C IV 1548/1551 A line intensity (Jo+2019 Fig 4a), NOT extinction corrected",
       "LU = photons/cm2/s/sr; adaptively smoothed, FWHM 3-10 deg", JO19],
      "FIMS_SPEAR/OVI/f04a.fits")
write("eos_jo19_temperature_f09.fits", from_healpix(SRC / "FIMS_SPEAR/OVI/f09.fits"), "1e5 K",
      ["Hot-gas temperature from the O VI / C IV intensity ratio (Jo+2019 Fig 9)",
       "Units 1e5 K (paper: (1.89 +- 0.06)e5 K for |b|>15 deg)", JO19],
      "FIMS_SPEAR/OVI/f09.fits")

# --- O VI (and dust-corrected lines) from the full Jo+2019 set ----------------
# eos-data/FIMS_SPEAR/Jo2019_CIV_OVI/ was extracted from fims_maps/allsky_cvi_ovi_maps.zip.
# Its f04a/f04d/f09 are byte-identical to eos-data/FIMS_SPEAR/OVI/.
# f04c = O VI (Fig 4c), verified against the paper figure: b>60 mean 4227 +- 1297 LU
# (paper: 4127 +- 1416), and same sky coverage as the O VI kernel map f04d.
# f05a/f05b = dust-corrected C IV / O VI (Fig 5), identified by sky coverage
# (C IV vs O VI footprint) and by being ~1.3x / ~1.5x the uncorrected maps.
J19 = SRC / "FIMS_SPEAR" / "Jo2019_CIV_OVI"
if J19.exists():
    shutil.copytree(J19, RAW / "FIMS_SPEAR" / "Jo2019_CIV_OVI", dirs_exist_ok=True)
    write("eos_jo19_ovi_f04c.fits", from_healpix(J19 / "f04c.fits"), "LU",
          ["O VI 1032/1038 A line intensity (Jo+2019 Fig 4c), NOT extinction corrected",
           "This is the O VI map used in Burkhart et al. 2025 (Eos paper)", JO19],
          "FIMS_SPEAR/Jo2019_CIV_OVI/f04c.fits")
    write("eos_jo19_ovi_dustcorr_f05b.fits", from_healpix(J19 / "f05b.fits"), "LU",
          ["O VI line intensity corrected for dust extinction (Jo+2019 Fig 5b)", JO19],
          "FIMS_SPEAR/Jo2019_CIV_OVI/f05b.fits")
    write("eos_jo19_civ_dustcorr_f05a.fits", from_healpix(J19 / "f05a.fits"), "LU",
          ["C IV line intensity corrected for dust extinction (Jo+2019 Fig 5a)", JO19],
          "FIMS_SPEAR/Jo2019_CIV_OVI/f05a.fits")
else:
    print("skip O VI: eos-data/FIMS_SPEAR/Jo2019_CIV_OVI not found")

# --- Eos boundary as an all-sky HEALPix mask (for all-sky / Local Bubble work) --
from matplotlib.path import Path as MplPath  # noqa: E402
_poly = MplPath(np.loadtxt(OUT / "eos_contour_10pct_lb.txt"))
for nside in (64, 256):
    lpix, bpix = hp.pix2ang(nside, np.arange(hp.nside2npix(nside)), lonlat=True)
    inside = _poly.contains_points(np.column_stack([lpix, bpix])).astype(np.int16)
    hp.write_map(OUT / f"eos_mask_h2_10pct_healpix_nside{nside}.fits", inside, nest=False,
                 coord="G", dtype=np.int16, overwrite=True,
                 extra_header=[("COMMENT", "Eos cloud: 1 inside the 10% contour of FIMS f03c, 0 outside"),
                               ("COMMENT", "RING ordering, Galactic. Same boundary as eos_contour_10pct_lb.txt")])
    print(f"wrote eos_mask_h2_10pct_healpix_nside{nside}.fits: {inside.sum()} pixels inside "
          f"({inside.sum() * hp.nside2pixarea(nside, degrees=True):.0f} deg^2)")
