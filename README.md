# Eos cloud data pack: Hα and X-ray excitation diagnostics

Data for the research project *"What is Exciting the Gas? Hα and X-ray Emission
Measure Diagnostics of the Eos Cloud and Local Bubble Interface."*

**New here? Read [GETTING_STARTED.md](GETTING_STARTED.md) first.** It shows
how to load the maps, plot the Eos contour, and use the contour with your own
data. This README is the detailed reference.

![quicklook](figures/quicklook_local_data.png)

## Start here

Install the Python packages first (inside your own virtual environment or conda env):

```bash
pip install -r requirements.txt
```

Everything in `data/cutouts/` is already on **one common Galactic grid**:

| | |
|---|---|
| Longitude | l = 15° to 55° (increasing to the left) |
| Latitude | b = 32° to 72° |
| Pixel size | 0.25°, 160 × 160 pixels, `GLON-CAR` / `GLAT-CAR` |

So you can divide one map by another pixel by pixel straight away. That
already covers Step 3's reprojection for these files.

```python
from load_eos_data import load, eos_outline
h2, wcs   = load("fims_h2_f03c")
xray, _   = load("rosat_R2")
mask, _   = load("mask_h2_10pct")    # 0 = outside, 1 = cloud edge ring, 2 = cloud core
l, b      = eos_outline()            # Eos boundary for overplotting
```

`python scripts/quicklook.py` remakes the figure above.

## What's in `data/cutouts/`

| File | What it is | Units | Native resolution |
|---|---|---|---|
| `eos_fims_h2_f03c.fits` | FIMS/SPEAR **ratio of H₂ fluorescence to total FUV intensity** (Jo+2017 Fig. 3c). This is the map that defines the Eos boundary. | % | ~0.9° (HEALPix nside 64), adaptively smoothed (median radius ~5°), so heavily oversampled here |
| `eos_fims_h2_intensity_f03a.fits` | FIMS/SPEAR **H₂ fluorescence intensity** (Jo+2017 Fig. 3a). Use this for the "color by H₂ intensity" scatter plot (Figure 2). | LU (photons cm⁻² s⁻¹ sr⁻¹) | same as above |
| `eos_mask_h2_10pct.fits` | **Eos cloud mask**: 0 = outside, 1 = 2°-wide ring just inside the boundary, 2 = cloud core | n/a | grid |
| `eos_contour_10pct_lb.txt` | Eos boundary outline as (l, b) vertices | deg | n/a |
| `eos_rosat_R2.fits` (+ `_err`) | ROSAT diffuse X-ray background, **R2 band** (half of the 1/4 keV band) | 10⁻⁶ counts s⁻¹ arcmin⁻² | ~12′ (nside 512) |
| `eos_rosat_R4.fits`, `eos_rosat_R5.fits` (+ `_err`) | ROSAT R4 and R5. R4+R5 is the 3/4 keV band, which traces hotter or more distant gas (the North Polar Spur) | 10⁻⁶ counts s⁻¹ arcmin⁻² | ~12′ |
| `eos_planck_av.fits` | Planck dust extinction A_V (DL07 model). This traces the total gas column. | mag | 5′ |
| `eos_co_mom0.fits`, `eos_co_mom0_m2_p2kms.fits` | CO(1–0) integrated intensity (full range, and −2 to +2 km/s). Eos is almost "CO-dark". | K m s⁻¹ | 0.25° |
| `EOS_CNM_HI4PI_ROHSA.fits`, `EOS_WNM_HI4PI_ROHSA.fits` | HI4PI 21 cm cubes split into cold (CNM) and warm (WNM) HI phases with ROHSA. These are **cubes (velocity, b, l) on their own TAN grid** centred at (35°, 50°), so reproject them before comparing. | see header | 16′ |

**The Eos boundary.** This is the largest closed loop of the **10% contour of
FIMS `f03c`**. It's computed with the same code
(`eos-data/pipeline/eos_contour.py`) that made the contours in the Eos paper
notebooks. The 10% level was chosen by eye, so feel free to test how
sensitive your results are to it, for example by trying the 9% or 11% contour
of `eos_fims_h2_f03c.fits`.

### Eos boundary files (all in `data/cutouts/`)

The same boundary is provided in four forms, so it can be used with any dataset:

| File | Format | Use it for |
|---|---|---|
| `eos_contour_10pct_lb.txt` | Plain text, 501 vertices, columns `l_deg b_deg` (Galactic) | Overplotting, or point-in-polygon tests on any catalog or map (`matplotlib.path.Path`) |
| `eos_mask_h2_10pct_healpix_nside64.fits` | All-sky HEALPix, RING, Galactic. 1 = inside, 0 = outside | All-sky maps at FIMS resolution |
| `eos_mask_h2_10pct_healpix_nside256.fits` | Same, at 0.23° pixels | Finer all-sky maps (Planck, HI4PI, 3D dust) |
| `eos_mask_h2_10pct.fits` | The common CAR grid. 0 = outside, 1 = 2°-wide edge ring, 2 = core | Everything in this pack |

The enclosed area is ~195 deg², centered near (l, b) ≈ (35°, 52°).

### Companion maps from the FIMS H₂ paper (Jo et al. 2017)

The FIMS files are named after figure panels of Jo et al. (2017), "Far-ultraviolet
fluorescent molecular hydrogen emission map of the Milky Way Galaxy," ApJS,
[doi:10.3847/1538-4365/aa8091](https://doi.org/10.3847/1538-4365/aa8091),
arXiv:1707.04992. For example, `f03c` is Figure 3, panel c. All of these are
at FIMS resolution (~1°, adaptively smoothed), so they compare like-for-like
with the H₂ maps.

| File | What it is (Jo+2017 panel) | Units |
|---|---|---|
| `eos_jo17_ebv_f04a.fits` | Dust reddening E(B−V), from Schlegel et al. 1998 (Fig. 4a) | mag |
| `eos_jo17_nhi_f04b.fits` | HI column density N(HI), LAB + Dickey & Lockman (Fig. 4b) | cm⁻² |
| `eos_jo17_halpha_f04c.fits` | Finkbeiner (2003) Hα at FIMS resolution (Fig. 4c) | R |
| `eos_jo17_halpha_dustcorr_f06b.fits` | Hα **corrected for dust extinction** (Fig. 6b) | R |
| `eos_jo17_fh2_f14a.fits` | Molecular fraction f(H₂) = 2N(H₂)/[2N(H₂)+N(HI)], as a fraction, not % (Fig. 14a) | — |
| `eos_jo17_iuv_f10.fits` | Effective FUV radiation field I_UV, relative to the Draine (1978) field, in 0.1 dex steps (Fig. 10). It tells you how strongly starlight illuminates each sightline, which bears directly on mechanism 1 (UV photoionization by stars). | Draine units |

These are **not** included as cutouts, but are in `data/healpix_allsky/FIMS_SPEAR/`:
- `UV_H2/f03d`: smoothing-radius map, in degrees (Fig. 3d).
- `UV_H2/f04d`: Planck CO map (Fig. 4d), which is blank at Eos's latitudes.
- `UV_H2/f15a`: gas-to-dust ratio map (Fig. 15a).
### Hot-gas tracers: C IV and gas temperature (Jo et al. 2019)

The files in `FIMS_SPEAR/OVI/` are figure panels of Jo et al. (2019), "Global
distribution of far-ultraviolet emissions from highly ionized gas in the Milky
Way," ApJS, [doi:10.3847/1538-4365/ab22ae](https://doi.org/10.3847/1538-4365/ab22ae),
arXiv:1905.07823. These lines trace gas at ~10⁵ K, which is exactly the
temperature of a conductive or mixing interface between 10⁶ K bubble gas and
cold cloud gas.

| File | What it is (Jo+2019 panel) | Units |
|---|---|---|
| `eos_jo19_ovi_f04c.fits` | **O VI** 1032/1038 Å line intensity (Fig. 4c), *not* extinction corrected. This is the O VI map used in the Eos paper (Burkhart et al. 2025). | LU |
| `eos_jo19_ovi_dustcorr_f05b.fits` | O VI corrected for dust extinction (Fig. 5b) | LU |
| `eos_jo19_civ_f04a.fits` | **C IV** 1548/1551 Å line intensity (Fig. 4a), *not* extinction corrected | LU |
| `eos_jo19_civ_dustcorr_f05a.fits` | C IV corrected for dust extinction (Fig. 5a) | LU |
| `eos_jo19_temperature_f09.fits` | Gas temperature from the O VI / C IV intensity ratio (Fig. 9) | 10⁵ K |

**Watch out:** in `eos-data/FIMS_SPEAR/OVI/`, despite the folder name,
`f04a` is the **C IV** map. The O VI map is `f04c`. `f04d` is only the O VI
smoothing-kernel FWHM, in degrees, and is not included as a cutout. The
complete Jo+2019 set (`f04a`–`d`, `f05a`/`b`, `f08`, `f09`, `f11`) is in
`data/healpix_allsky/FIMS_SPEAR/Jo2019_CIV_OVI/`. `f08` (median ≈ 0.74,
probably the O VI/C IV intensity ratio) and `f11` are not identified yet, so
they aren't included as cutouts.

**The O VI hole.** Median values across the Eos mask:

| | O VI (LU) | O VI dust-corrected (LU) | C IV (LU) | O VI / C IV |
|---|---|---|---|---|
| Cloud core | 3,548 | 4,532 | 7,334 | 0.48 |
| Edge ring | 4,260 | 5,373 | 7,140 | 0.57 |
| Outside | 4,702 | 5,556 | 6,975 | 0.65 |

O VI is ~25% fainter toward the cloud core, while C IV barely changes. Part of
that is extinction, since O VI at 1032 Å is absorbed more strongly than C IV
at 1550 Å, but the dip survives the dust correction (4,532 vs 5,556 LU). The
temperature map (`f09`, ≈1.9×10⁵ K) shows almost no inside/outside contrast.
All these maps are smoothed by 3–10°, comparable to the size of Eos, so treat
them as cloud-averaged values, not resolved maps.

`data/healpix_allsky/` has the original all-sky HEALPix files (ROSAT R2/R4/R5,
the Hα maps, the R1 SkyView image and the FIMS/SPEAR products), in case you
want to make your own cutouts.
Read them with `healpy.read_map(path, nest=False)`. The ROSAT files are stored
in NESTED order, and getting this wrong produces stripy garbage.

## Hα and the full 1/4 keV band (downloaded from public archives)

```bash
pip install astroquery
python scripts/fetch_online_data.py
python scripts/build_cutouts.py
```

The fetch script adds these files to `data/cutouts/`:

| File | What it is | Units | Resolution |
|---|---|---|---|
| `eos_halpha_finkbeiner.fits` (+ `_err`) | Finkbeiner (2003) all-sky Hα composite. North of δ ≈ −30° it is WHAM data. From NASA LAMBDA. | Rayleigh | 6′ map, effectively ~1° where it's WHAM |
| `eos_halpha_wham.fits` | WHAM-SS DR1 (Haffner et al. 2016), integrated over −80 to +80 km/s, HEALPix version from LAMBDA | Rayleigh (check against the Finkbeiner map) | 1° |
| `eos_rosat_R1.fits` | ROSAT R1 band, fetched from SkyView (`RASS Background 1`). The SkyView file has no units keyword. Units are inferred: median R1/R2 = 0.65 and the R1–R2 correlation is 0.92, consistent with the same units as R2. | 10⁻⁶ counts s⁻¹ arcmin⁻² | ~12′ |
| `eos_rosat_R12.fits` | **The 1/4 keV band, R1 + R2.** Use this one for the project. | 10⁻⁶ counts s⁻¹ arcmin⁻² | ~12′ |

**Use the WHAM map (`eos_halpha_wham.fits`) as your main Hα map.** Below
δ ≈ +15° the Finkbeiner composite switches to SHASSA data, which is higher
resolution but much noisier. That's the speckled patch in its lower-right
corner (l ≲ 30°, b ≲ 50°), right next to Eos. WHAM is uniform across the
whole field. See `figures/gallery_all_maps.png`.

Away from that patch, the two Hα maps agree: after smoothing Finkbeiner to WHAM's 1° beam, the median
ratio is 1.00 and the pixel correlation is 0.96. Inside the Eos contour,
Hα ≈ 0.8 R, i.e. EM ≈ 2 cm⁻⁶ pc. There are two compact bright spots south of
the cloud, near (l, b) ≈ (43°, 38°) and (27°, 40°). These are discrete
sources, not diffuse interface emission, so mask them before computing ratios.

Neither Hα map is corrected for dust extinction. At A_V ≲ 0.5 toward Eos that
correction is small (~10–20%), but you should mention it in your paper.

### Corrections to the project sheet's code

- SkyView has no survey called `'WHAM'`. The WHAM-based all-sky Hα map on
  SkyView is the Finkbeiner (2003) composite, listed as **`'H-Alpha Comp'`**.
- `'ROSAT WFC F1'` is the ROSAT *Wide Field Camera* (extreme UV). It is **not**
  the 1/4 keV X-ray band. The Snowden diffuse maps are listed on SkyView as
  **`'RASS Background 1'`** through **`'RASS Background 7'`** (bands R1–R7).
  Check exact names with `SkyView.list_surveys()`.

## Physics caveats worth thinking about

1. **Eos absorbs the X-rays.** The dark patch in R2 inside the contour is
   a *shadow* (Burkhart et al. 2025 used it to place Eos in front of the X-ray
   emitting gas). So a low X-ray signal there does not necessarily mean "no hot
   gas at the interface." Think about foreground versus background emission
   before you interpret Hα/X-ray. R4+R5 is much less absorbed, so comparing it
   with R2 is a useful check.
2. **The units don't cancel.** Hα is in Rayleigh and ROSAT is in counts
   s⁻¹ arcmin⁻². The ratio is still a useful *relative* diagnostic across the
   cloud. Converting the X-ray map to an emission measure needs a plasma model
   (T ~ 10⁶ K, see Snowden et al. 1997).
3. **Resolution.** FIMS is ~1°, WHAM is ~1°, and ROSAT is ~12′. Smooth
   everything to ~1° before computing pixel-by-pixel ratios. Neighbouring
   0.25° pixels are not independent points in your scatter plot (Figure 2).

## Rebuilding

```bash
python scripts/build_cutouts.py
```

This reads from `../../eos-data`. It needs `healpy`, `reproject`, `astropy`
and `scipy`.
# PHYS345Research
