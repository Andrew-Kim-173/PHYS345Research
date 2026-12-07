Research Project Sheet

What is Exciting the Gas? Hα and X-ray Emission Measure Diagnostics of the Eos Cloud and Local Bubble Interface

Datasets: FIMS/SPEAR H₂ maps (provided by Prof. Burkhart), WHAM Hα survey, ROSAT soft X-ray all-sky survey, HI4PI Access: WHAM, ROSAT, and HI4PI queryable via astroquery; FIMS maps shared by Prof. Burkhart Level: College student; some physics background helpful Goal: One RNAAS-length result (~1000 words, 2–3 figures)

The Science Question

The Eos cloud sits at the wall of the Local Bubble — a hot, X-ray-emitting cavity in the ISM carved by ancient supernovae that surrounds the solar system. At this boundary, hot gas (T ~ 10⁶ K) collides with cold molecular gas (T ~ 10–100 K), creating a turbulent interface where gas is being ionized, excited, and dissociated.

The FIMS/SPEAR data show that Eos glows in far-UV H₂ fluorescence — the molecular gas is being irradiated. But by what? There are three candidate excitation mechanisms:

UV photoionization by nearby hot stars — photons with E > 13.6 eV ionize hydrogen, producing Hα recombination emission

Hot gas thermal conduction and charge exchange — the hot Local Bubble plasma heats the boundary layer directly, producing both Hα and X-ray emission

Shock ionization — the Local Bubble expanding into the cold cloud wall drives shocks, exciting gas at the interface

The ratio of Hα to soft X-ray surface brightness is a powerful diagnostic of which mechanism dominates. If UV stars drive the ionization, Hα should be bright relative to X-ray. If the hot bubble gas is the primary driver, X-ray and Hα should be correlated and trace the same interface geometry. If shocks dominate, the ratio should have a characteristic value set by shock velocity.

Your project: Compute spatially-resolved emission measures from Hα and ROSAT soft X-ray data toward the Eos cloud, map the Hα/X-ray ratio, and test whether it varies across the cloud in a way that distinguishes between excitation mechanisms.

Why it's original: The Eos paper used X-ray absorption to constrain distance and used O VI as a hot gas tracer. But a pixel-by-pixel Hα/X-ray emission measure map of the Eos boundary — and a diagnostic ratio map — has not been computed. This directly probes the cloud-bubble interaction physics.

Background: The Emission Measure

The emission measure EM quantifies the column of ionized gas:

EM = ∫ nₑ² dl [cm⁻⁶ pc]

It can be estimated from Hα surface brightness:

EM ≈ I(Hα) / 0.36 [Rayleigh → cm⁻⁶ pc, for T = 8000 K]

where 1 Rayleigh = 10⁶/4π photons cm⁻² s⁻¹ sr⁻¹. A higher EM means more ionized gas along the line of sight.

The soft X-ray surface brightness (ROSAT 1/4 keV band) traces hot gas at T ~ 10⁶ K. The ratio:

R = I(Hα) / I(X-ray)

distinguishes excitation regimes:

R large (bright Hα, faint X-ray): UV photoionization by stars dominates

R small (faint Hα, bright X-ray): hot bubble plasma dominates

R spatially varying: mixed or geometry-dependent excitation — perhaps UV-dominated on the side facing nearby stars, X-ray-dominated facing the bubble interior

Papers to Read First

Burkhart et al. (2025) — "A Nearby Dark Molecular Cloud in the Local Bubble Revealed via H₂ Fluorescence," Nature Astronomy, DOI: 10.1038/s41550-025-02541-7 — the Eos discovery paper. Read the full paper, paying special attention to how the X-ray data was used and what the North Polar Spur connection means physically.

Haffner et al. (2003) — "The Wisconsin Hα Mapper Northern Sky Survey" — describes the WHAM Hα all-sky survey you will use. Read the abstract and Section 2 for the data description and units. ADS: https://ui.adsabs.harvard.edu/abs/2003ApJS..149..405H

Snowden et al. (1997) — "ROSAT Survey Diffuse X-Ray Background Maps" — describes the ROSAT all-sky X-ray maps. Read the introduction to understand what the 1/4 keV band traces and what units the data is in. ADS: https://ui.adsabs.harvard.edu/abs/1997ApJ...485..125S

After reading: write in your research log — what is the Local Bubble and how did it form? What does soft X-ray emission at 1/4 keV trace, and why is this band most sensitive to the Local Bubble hot gas?

Step 1 — Set Up Your Research Folder

In Claude Code or Claude chat:

"I am setting up a Python research project called phys345_research. Please create: data/, notebooks/, figures/, notes/ folders. Create a Jupyter notebook called eos_excitation_diagnostics.ipynb in notebooks/ with cells for: (1) imports of numpy, matplotlib, scipy, astropy, and astroquery, (2) a markdown cell describing the project goal — computing Hα and X-ray emission measures toward the Eos cloud to diagnose excitation mechanisms, (3) placeholder cells for: Load FIMS H2, Load WHAM Halpha, Load ROSAT Xray, Reproject to common grid, Compute emission measure, Compute ratio map, Interpret results, Make figures."

Step 2 — Define the Eos Region and Load FIMS H₂

The Eos cloud is centered near the North Polar Spur at high Galactic latitude. Load the FIMS H₂ map and identify the Eos cloud footprint:

from astropy.io import fits
from astropy.wcs import WCS
import numpy as np
import matplotlib.pyplot as plt

# Load FIMS H2 map (provided by Prof. Burkhart)
hdul = fits.open('path/to/fims_h2_map.fits')
fims_h2 = hdul[0].data
wcs = WCS(hdul[0].header)

print("Map shape:", fims_h2.shape)
print("Units:", hdul[0].header.get('BUNIT', 'check header'))

Make a map of the Eos region — roughly a 30°×30° region at the coordinates given in Burkhart et al. (2025). This is your reference footprint for all subsequent analysis.

Step 3 — Load WHAM Hα and ROSAT X-ray Data

WHAM Hα (Wisconsin H-Alpha Mapper):

from astroquery.skyview import SkyView
import astropy.units as u
from astropy.coordinates import SkyCoord

# Eos cloud center — get exact coordinates from Burkhart+2025
eos_coord = SkyCoord(l=EOS_L*u.deg, b=EOS_B*u.deg, frame='galactic')

halpha_images = SkyView.get_images(
    position=eos_coord,
    survey=['WHAM'],
    radius=20*u.deg
)
halpha_data = halpha_images[0][0].data
halpha_header = halpha_images[0][0].header
print("Hα units:", halpha_header.get('BUNIT'))

ROSAT 1/4 keV soft X-ray:

xray_images = SkyView.get_images(
    position=eos_coord,
    survey=['ROSAT WFC F1'],   # 1/4 keV band
    radius=20*u.deg
)
xray_data = xray_images[0][0].data

Make side-by-side plots of Hα and X-ray over the Eos region. Overlay the FIMS H₂ contours on each. Do the three tracers peak in the same place, or are they spatially offset?

Data loading prompt:

"I loaded WHAM Hα and ROSAT 1/4 keV X-ray maps using astroquery for a 20°×20° region around the Eos cloud. The Hα map has units [describe from header] and the X-ray map has units [describe]. I also have a FIMS H₂ map. I want to: (1) reproject all three maps to the same WCS grid at 1° resolution using astropy.reproject, (2) overlay FIMS H₂ contours on both the Hα and X-ray maps, (3) make a 3-panel figure. Can you help me with the reprojection and plotting?"

Step 4 — Compute the Hα Emission Measure

Convert WHAM Hα surface brightness (in Rayleigh) to emission measure:

# Check WHAM units — should be in Rayleigh (R)
# If in milli-Rayleigh: divide by 1000 first

halpha_R = halpha_reprojected  # in Rayleigh

# Emission measure: EM = I(Ha) / 0.36  [cm^-6 pc, for T=8000K]
EM = halpha_R / 0.36

print(f"EM range: {EM.min():.2f} to {EM.max():.2f} cm^-6 pc")
print(f"Typical Local Bubble EM ~ 1-10 cm^-6 pc for comparison")

Plot the EM map of the Eos region. Where is the emission measure highest — at the cloud edge, inside the cloud, or outside?

Unit conversion prompt:

"I have a WHAM Hα map in units of Rayleigh. I want to convert this to emission measure EM = ∫ ne² dl in units of cm⁻⁶ pc. The conversion is EM = I(Hα)/0.36 for gas at T=8000K. Can you explain: (1) what assumptions go into this conversion, (2) what temperature dependence there is, and (3) what a typical emission measure of 1-10 cm⁻⁶ pc tells us about the density and path length of the ionized gas?"

Step 5 — Compute the Hα/X-ray Ratio Map

import numpy as np

# Avoid division by zero
xray_safe = np.where(xray_reprojected > 0, xray_reprojected, np.nan)

ratio = halpha_reprojected / xray_safe
log_ratio = np.log10(ratio)

fig, axes = plt.subplots(1, 3, figsize=(15, 4))

im0 = axes[0].imshow(np.log10(halpha_reprojected), cmap='Reds',
                      origin='lower')
axes[0].set_title('log Hα [Rayleigh]')
plt.colorbar(im0, ax=axes[0])

im1 = axes[1].imshow(np.log10(xray_reprojected), cmap='Blues',
                      origin='lower')
axes[1].set_title('log ROSAT 1/4 keV')
plt.colorbar(im1, ax=axes[1])

im2 = axes[2].imshow(log_ratio, cmap='RdBu_r', origin='lower')
axes[2].set_title('log(Hα / X-ray)')
plt.colorbar(im2, ax=axes[2])

# Overlay FIMS H2 contours on all panels
for ax in axes:
    ax.contour(h2_reprojected, levels=5, colors='green', linewidths=0.8,
               alpha=0.7)

plt.suptitle('Eos Cloud: Excitation Diagnostic Maps')
plt.tight_layout()
plt.savefig('../figures/eos_excitation_ratio.png', dpi=150)

Step 6 — Interpret the Ratio Map

This is the key scientific result. Look at the spatial structure of the Hα/X-ray ratio:

Questions to answer in your research log:

Is the ratio uniform across the cloud, or does it vary spatially?

Where is the ratio highest — does this correspond to the side of Eos facing nearby UV stars, or the side facing the Local Bubble interior?

Where is the ratio lowest — does this correspond to where X-ray absorption by Eos is strongest (as seen in the Burkhart+2025 paper)?

Does the FIMS H₂ emission peak in a region of high or low Hα/X-ray ratio? What does this tell you about whether UV photons that excite H₂ also ionize the surrounding gas?

Is the emission measure consistent with Local Bubble hot gas ionizing the boundary, or does it require additional UV sources?

Interpretation prompt:

"I computed a pixel-by-pixel map of the Hα/X-ray surface brightness ratio toward the Eos molecular cloud. The ratio map shows [describe the spatial pattern]. The FIMS H₂ emission contours overlap with regions of [high/low/intermediate] ratio. The emission measure in the Hα-bright regions is approximately [value] cm⁻⁶ pc. Can you help me interpret: (1) what excitation mechanism this ratio is consistent with — UV photoionization, hot gas thermal conduction/charge exchange, or shocks, (2) why the ratio might vary spatially across the cloud, and (3) what the spatial offset or alignment between H₂, Hα, and X-ray tells us about the cloud-bubble interface geometry?"

The Key Figures

Figure 1: Three-panel map of log Hα, log X-ray, and log(Hα/X-ray) with FIMS H₂ contours overlaid on each panel.

Figure 2: Scatter plot of Hα emission measure vs. ROSAT X-ray surface brightness, one point per pixel, color-coded by FIMS H₂ intensity. Does the relationship change in the H₂-bright vs H₂-faint regions?

What a Publishable Result Looks Like

An RNAAS from this project would contain:

A brief introduction to the Local Bubble interface and why the excitation mechanism matters

Figure 1: the three-panel diagnostic map

Figure 2: EM vs X-ray scatter colored by H₂

~600 words interpreting the spatial variation in the ratio and what it implies about the dominant ionization source at the Eos cloud boundary

A finding that the ratio varies across the cloud — UV-dominated on one face, hot-gas-dominated on the other — would be a genuinely new and physically meaningful result about the geometry of the Local Bubble-cloud interaction.
