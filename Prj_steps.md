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


