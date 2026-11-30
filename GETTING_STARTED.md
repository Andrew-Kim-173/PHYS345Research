# Getting started with the Eos data pack

This pack contains multiwavelength maps toward the **Eos molecular cloud**
(Burkhart et al. 2025, *Nature Astronomy*), plus the cloud's boundary
(contour). Every map is already cut out and aligned on one common sky grid, so
you can compare maps pixel by pixel straight away.

For the full description of every file, its units and its source, see
`README.md`. This page is the quick version.

## 1. Unzip and install

```bash
unzip eos_excitation_data.zip
cd eos_excitation_data
pip install -r requirements.txt
```

Use Python 3.9 or newer, ideally in its own environment (conda or venv). Run
your code, or keep your Jupyter notebook, **inside the `eos_excitation_data`
folder**, so that `from load_eos_data import ...` works.

## 2. What's in the folder

```
eos_excitation_data/
├── README.md              full description of every file, units, sources, caveats
├── GETTING_STARTED.md     this page
├── load_eos_data.py       small helper for loading maps
├── requirements.txt
├── data/
│   ├── cutouts/           ← start here: all maps on one common grid, + the Eos contour
│   └── healpix_allsky/    original all-sky maps, if you want to make your own cutouts
├── figures/               gallery of every map, quicklook figure
└── scripts/               code that built the pack (needs the original eos-data folder)
```

**The common grid:** Galactic longitude l = 15°–55°, latitude b = 32°–72°,
0.25° pixels (160 × 160). Longitude increases to the left, as on the sky.
Open `figures/gallery_all_maps.png` to see every map at once.

**Main maps** (file names in `data/cutouts/` start with `eos_`):

| What | Name for `load()` | Units |
|---|---|---|
| H₂ fluorescence (FIMS/SPEAR) | `fims_h2_intensity_f03a`, `fims_h2_f03c` (H₂/FUV ratio) | LU, % |
| Hα (WHAM) | `halpha_wham` | Rayleigh |
| Soft X-ray, 1/4 keV (ROSAT) | `rosat_R12` (also `R1`, `R2`) | 10⁻⁶ counts s⁻¹ arcmin⁻² |
| X-ray, 3/4 keV (ROSAT) | `rosat_R4`, `rosat_R5` | 10⁻⁶ counts s⁻¹ arcmin⁻² |
| O VI and C IV (~10⁵ K gas) | `jo19_ovi_f04c`, `jo19_civ_f04a` (+ dust-corrected versions) | LU |
| Dust | `planck_av`, `jo17_ebv_f04a` | mag |
| Atomic and molecular gas | `jo17_nhi_f04b`, `jo17_fh2_f14a`, `co_mom0` | cm⁻², fraction, K m/s |

LU = photons cm⁻² s⁻¹ sr⁻¹.

## 3. The Eos contour

The cloud boundary is the 10% contour of the FIMS H₂/FUV ratio map, the same
contour used in the Eos paper. It covers ~195 deg² around (l, b) ≈ (35°, 52°).
It comes in four forms, all in `data/cutouts/`:

| File | What it is | Use it for |
|---|---|---|
| `eos_contour_10pct_lb.txt` | Outline: 501 points, columns `l_deg b_deg` (Galactic, degrees) | Drawing the outline; testing whether positions are inside |
| `eos_mask_h2_10pct.fits` | Mask on the common grid: 0 outside, 1 edge ring (2° wide), 2 core | Everything in this pack |
| `eos_mask_h2_10pct_healpix_nside64.fits` | All-sky HEALPix mask, 1 inside / 0 outside (Galactic, RING) | Your own all-sky maps, ~1° resolution |
| `eos_mask_h2_10pct_healpix_nside256.fits` | Same, at 0.23° resolution | Your own all-sky maps, finer resolution |

## 4. Look at the data

**List the available maps:**

```python
from load_eos_data import available
print(available())
```

**Plot a map with the Eos contour:**

```python
import matplotlib.pyplot as plt
from load_eos_data import load, eos_outline

data, wcs = load("jo19_ovi_f04c")          # any name from available()
l, b = eos_outline()

ax = plt.subplot(projection=wcs)
ax.imshow(data, origin="lower", cmap="viridis")
ax.plot(l, b, color="cyan", transform=ax.get_transform("galactic"))
ax.set_xlabel("Galactic longitude")
ax.set_ylabel("Galactic latitude")
plt.savefig("my_first_map.png", dpi=150)
```

`transform=ax.get_transform("galactic")` tells matplotlib that the outline
is in sky coordinates, not pixels. Keep that part.

**Compare inside and outside the cloud:**

```python
import numpy as np
from load_eos_data import load

xray, _ = load("rosat_R12")
mask, _ = load("mask_h2_10pct")   # 0 = outside, 1 = edge ring, 2 = core

for value, name in [(2, "core"), (1, "edge"), (0, "outside")]:
    print(name, np.median(xray[mask == value]))
```

**Divide two maps pixel by pixel.** This works because they share one grid:

```python
halpha, _ = load("halpha_wham")
xray, _ = load("rosat_R12")
ratio = halpha / xray
```

## 5. Use the contour with your own data

**On an all-sky HEALPix map** (Planck, HI4PI, 3D-dust slices, ...):

```python
import healpy as hp
import numpy as np

my_map = hp.read_map("data/healpix_allsky/RASS_SXRB_R2.fits", nest=False)  # your map here
eos = hp.read_map("data/cutouts/eos_mask_h2_10pct_healpix_nside256.fits")

# match resolutions, then select the cloud
nside = hp.get_nside(my_map)
eos = hp.ud_grade(eos, nside) > 0.5
print("pixels inside Eos:", eos.sum(), " median value:", np.median(my_map[eos]))
```

Your map must be in **Galactic** coordinates. If it is equatorial, rotate it
first (`hp.Rotator(coord=["C", "G"]).rotate_map_pixel(my_map)`).

**On any list of sky positions** (a star catalog, sightlines, ...):

```python
import numpy as np
from matplotlib.path import Path

outline = Path(np.loadtxt("data/cutouts/eos_contour_10pct_lb.txt"))
my_l = np.array([35.0, 10.0])     # Galactic longitude, degrees
my_b = np.array([52.0, 20.0])     # Galactic latitude, degrees
inside = outline.contains_points(np.column_stack([my_l, my_b]))
print(inside)                     # [ True False]
```

If your catalog is in RA/Dec, convert it first:
`SkyCoord(ra=..., dec=..., unit="deg").galactic.l.deg` (and `.b.deg`), with
`from astropy.coordinates import SkyCoord`.

**On your own FITS image:** reproject it onto the pack's grid with the
`reproject` package, then use `eos_mask_h2_10pct.fits`:

```python
from astropy.io import fits
from reproject import reproject_interp
from load_eos_data import load

_, grid_wcs = load("mask_h2_10pct")
with fits.open("your_image.fits") as hdul:
    on_grid, _ = reproject_interp(hdul[0], grid_wcs, shape_out=(160, 160))
```

## 6. Opening files without the helper

Every cutout is an ordinary FITS image, so any FITS tool (astropy, DS9,
TOPCAT) opens it. Units are in the header (`BUNIT`) and the source of each map
is in the `COMMENT` lines:

```python
from astropy.io import fits
from astropy.wcs import WCS

with fits.open("data/cutouts/eos_halpha_wham.fits") as hdul:
    data = hdul[0].data
    header = hdul[0].header
wcs = WCS(header)
print(header["BUNIT"])
for line in header["COMMENT"]:
    print(line)
```

## 7. Things to know before drawing conclusions

- **Resolutions differ.** FIMS maps (H₂, O VI, C IV) are ~1° and adaptively
  smoothed by 3–10°, WHAM Hα is 1°, ROSAT is ~12′ and Planck is 5′. Smooth
  to a common ~1° before comparing pixel by pixel. Neighboring 0.25° pixels
  are not independent measurements.
- **Eos casts an X-ray shadow.** The cloud absorbs soft X-rays from behind it,
  so the 1/4 keV maps are dimmer inside the contour partly for that reason.
- **Two files are named confusingly.** In the original FIMS folder `OVI/`,
  the file `f04a` is **C IV**, not O VI. In this pack, the names
  `jo19_ovi_f04c` and `jo19_civ_f04a` are correct.
- **The contour level is a choice.** The 10% level was picked by eye. Check
  whether your result changes with the 9% or 11% contour of `fims_h2_f03c`.

## 8. Citing

If you use these data, please cite the original sources:

- Eos cloud and contour: Burkhart et al. 2025, *Nature Astronomy*, doi:10.1038/s41550-025-02541-7
- FIMS/SPEAR H₂ maps: Jo et al. 2017, ApJS, doi:10.3847/1538-4365/aa8091
- FIMS/SPEAR O VI and C IV maps: Jo et al. 2019, ApJS, doi:10.3847/1538-4365/ab22ae
- WHAM Hα: Haffner et al. 2003, ApJS 149, 405; Haffner et al. 2016, ApJS 223, 10
- Composite Hα: Finkbeiner 2003, ApJS 146, 407
- ROSAT diffuse X-ray maps: Snowden et al. 1997, ApJ 485, 125
- Planck dust: Planck Collaboration 2016, A&A 596, A109
- HI4PI: HI4PI Collaboration 2016, A&A 594, A116
