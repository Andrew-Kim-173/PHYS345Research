"""Download the public datasets missing from eos-data, into data/healpix_allsky/.

  1. Finkbeiner (2003) composite Halpha (WHAM + VTSS + SHASSA), HEALPix nside 512,
     6' resolution, from NASA LAMBDA (map + error), ~12 MB each.
  2. WHAM-SS DR1 Halpha (Haffner+2016), CADE HEALPix version, nside 256, 1 deg,
     integrated -80..+80 km/s, from NASA LAMBDA, ~3 MB.
  3. ROSAT RASS diffuse background band R1 (Snowden+1997), via SkyView
     (needs `pip install astroquery`). LAMBDA no longer hosts the RASS HEALPix maps,
     so this is fetched as an image already cut out around Eos.

Then run:  python scripts/build_cutouts.py
"""
from pathlib import Path
import urllib.request

PACK = Path(__file__).resolve().parent.parent
RAW = PACK / "data" / "healpix_allsky"
RAW.mkdir(parents=True, exist_ok=True)

LAMBDA = "https://lambda.gsfc.nasa.gov/data/foregrounds"
FILES = {
    "lambda_halpha_fwhm06_0512.fits": f"{LAMBDA}/halpha/lambda_halpha_fwhm06_0512.fits",
    "lambda_halpha_error_fwhm06_0512.fits": f"{LAMBDA}/halpha/lambda_halpha_error_fwhm06_0512.fits",
    "lambda_WHAM_1_256.fits": f"{LAMBDA}/wham/lambda_WHAM_1_256.fits",
}

for name, url in FILES.items():
    out = RAW / name
    if out.exists():
        print("already have", name)
        continue
    print("downloading", url)
    urllib.request.urlretrieve(url, out)
    print(f"  -> {out} ({out.stat().st_size / 1e6:.1f} MB)")

# --- ROSAT R1 via SkyView ------------------------------------------------------
r1_out = RAW / "skyview_rass_R1_eos.fits"
if r1_out.exists():
    print("already have", r1_out.name)
else:
    try:
        from astroquery.skyview import SkyView
        import astropy.units as u
        from astropy.wcs import WCS
    except ImportError:
        raise SystemExit("ROSAT R1 needs astroquery:  pip install astroquery  then rerun.")
    from astropy.coordinates import SkyCoord
    survey = "RASS Background 1"  # Snowden+1997 band R1 (SkyView's "ROSAT Diffuse" group)
    eos = SkyCoord(l=35 * u.deg, b=52 * u.deg, frame="galactic")
    print(f"querying SkyView for '{survey}' (can take a minute or two)...")
    # 60x60 deg around Eos at 0.1 deg pixels, in J2000 (SkyView's default frame).
    # Do NOT pass coordinates="Galactic": astroquery always sends the position as an
    # RA/Dec string, and SkyView would then read those RA/Dec numbers as l, b and
    # return the wrong patch of sky. build_cutouts.py reprojects to Galactic.
    hdul = SkyView.get_images(position=eos, survey=[survey], projection="Car",
                              width=60 * u.deg, height=60 * u.deg, pixels=600, cache=False)[0]
    w = WCS(hdul[0].header)
    centre = w.pixel_to_world(299.5, 299.5).galactic
    print(f"  image centre: l={centre.l.deg:.1f}, b={centre.b.deg:.1f} (should be ~35, ~52)")
    if abs(centre.l.deg - 35) > 2 or abs(centre.b.deg - 52) > 2:
        raise SystemExit("SkyView returned the wrong sky region; not saving it.")
    hdul[0].header["SVSURVEY"] = survey
    hdul.writeto(r1_out, overwrite=True)
    print("  ->", r1_out)

# --- show units so they can be checked ----------------------------------------
from astropy.io import fits  # noqa: E402
for f in sorted(RAW.glob("*.fits")):
    if f.name.startswith(("lambda_", "skyview_")):
        with fits.open(f) as h:
            for hd in h:
                units = {k: v for k, v in hd.header.items() if k.startswith(("TUNIT", "BUNIT", "TTYPE"))}
                if units:
                    print(f.name, units)
