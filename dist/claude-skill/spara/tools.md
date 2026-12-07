# Tools by task step

Read this when choosing a tool for a step. It covers only what a general astropy guide does not
(units, coordinates, FITS, WCS objects, tables and time are left to such a guide). Each entry
names the document that was opened to write it and the date it was checked. Tools change:
check the installed version's documentation before relying on an option named here.

## PSF photometry in crowded fields (S5, C7)
- Tool: photutils `PSFPhotometry`, or `IterativePSFPhotometry`, which repeats detection and fitting on the residual image to find stars hidden by brighter neighbours. Overlapping stars are fitted together through a grouper (`SourceGrouper`). Image-based PSF models (`ImagePSF`) are built from isolated stars with `EPSFBuilder`. DAOPHOT is the established program for the same task.
- When: stars overlap or neighbours add light to the aperture. For isolated stars, aperture photometry is often enough.
- Pitfalls: subtract the background before fitting; keep the fit region small and on the bright core; a point-sampled model on undersampled stars biases fluxes, so use a pixel-integrated model; very large groups are slow and fit poorly; an image PSF is zero outside its stamp, so wing flux is missed. Check that the residual image looks like noise.
- Checked: photutils PSF user guide, v3.1.1 (docs.astropy.org/projects/photutils), 2026-11-30. Stetson 1987, PASP 99, 191, "DAOPHOT - A computer program for crowded-field stellar photometry" (record only: title and journal, via Crossref), 2026-11-30.

## Completeness from artificial stars (C7)
- Method: add stars of known position and brightness to the real images, run the same detection and photometry, and record the fraction recovered and the brightness bias by magnitude and radius.
- When: whenever star counts, the main-sequence width or the turnoff depend on faint or central stars.
- Pitfalls: stars added too densely change the crowding being tested; added stars must go through the identical pipeline, not a shortcut.
- Checked: Anderson et al. 2008, AJ 135, 2055, ACS Survey of Globular Clusters V (abstract: the reduction was built to run artificial-star tests for each cluster), arXiv:0804.2025, 2026-11-30.

## Astrometric solution (S4)
- Tool: astrometry.net `solve-field`. It writes the solution as `.wcs`, a new FITS file with the WCS header as `.new`, and the matched stars as `.corr`.
- When: the images have no WCS, or the header pointing may be wrong.
- Pitfalls: index files must match the field size (quads of roughly 10% to 100% of the field width). Scale hints (`--scale-units`, `--scale-low`, `--scale-high`) and position hints (`--ra`, `--dec`, `--radius`) speed up the search but restrict it, so a wrong header pointing used as a hint can make the solve fail; retry without the position hint. Large images may need `--downsample`.
- Checked: astrometry.net README (astrometry.net/doc/readme.html), 2026-11-30. Lang et al. 2010, AJ 139, 1782, arXiv:0910.2233, 2026-11-30.

## Period search (L3, L4, L5)
- Lomb–Scargle: astropy `LombScargle` takes frequency in cycles per unit time. `scipy.signal.lombscargle` takes angular frequency (rad per unit time); mixing the two shifts periods by 2π. More Fourier terms (`nterms`) fit non-sinusoidal shapes but can add spurious peaks. The false-alarm probability depends on the sampling and the frequency grid, assumes no signal, and does not show that the highest peak is the true period.
- Window function and aliases: compute the periodogram of the sampling alone (all values set to one, no centring, no floating mean) and look for daily or other strong features. A nightly cadence makes aliases at the true frequency plus multiples of the window frequency, and the highest peak is often an alias. A one-term periodogram of an eclipsing binary can peak at an alias of the true period, because a sinusoid cannot fit both eclipses.
- Box least squares: astropy `BoxLeastSquares` searches for box-shaped dips (transits, eclipses). It is more sensitive to the period grid than Lomb–Scargle; a coarse grid can miss the true period. `compute_stats` gives statistics for checking a peak.
- Phase dispersion minimization: a period search that does not assume a sinusoid (Stellingwerf 1978).
- Checked: astropy Lomb–Scargle and BLS guides, v8.0.3 (docs.astropy.org), 2026-11-30. SciPy `lombscargle` reference, v1.18.0, 2026-11-30. VanderPlas 2018, ApJS 236, 16, arXiv:1703.09824 (sections 3 and 7 on window functions and aliases, the eclipsing-binary example), 2026-11-30. Stellingwerf 1978, ApJ 224, 953, "Period determination using phase dispersion minimization" (record only, via Crossref), 2026-11-30.

## Instrumental signals (L2, L6)
- Method: run the same period search on comparison and neighbouring stars of similar brightness and colour. A peak that appears in them comes from the instrument, the conditions or the reduction, not from the target.
- Checked: no source opened for this entry; it is stated as a working practice.

## Barycentric time (L1)
- Tool: astropy `Time.light_travel_time` with the target's `SkyCoord` and the observatory `EarthLocation` (barycentric by default); add the correction to times in the TDB scale. State the time scale with every time stamp.
- Checked: astropy Time guide, v8.0.3, 2026-11-30. Eastman, Siverd & Gaudi 2010, PASP 122, 935, arXiv:1005.4415 (BJD_TDB as the recommended time stamp, with the time standard stated), 2026-11-30.
