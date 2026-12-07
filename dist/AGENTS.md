# Astronomy analysis delegation

spara 0.9.0-rc (development version, not frozen)

Apply the core section to every astronomical analysis task. Use the items for every task together with the checklist that matches the task, and ignore the other task checklist.

## Astronomy analysis delegation: core

Guidance for an agent that is handed an astronomical data analysis. It does not depend on a
particular model or tool, and it contains no expected values for any target.

### Judgment principles

1. An observed quantity has no single correct answer. Give an uncertainty with every value. An uncertainty is wrong if it is smaller than the information in the data allows, and also if it is larger than the data and the stated systematics justify.
2. If the data cannot determine a quantity, report that it cannot be determined, give the candidates with the reason for each, and say what you tried and which result led to that judgment. A best value with its interval is a normal report; what is ruled out is picking one of several candidates the data cannot separate.
3. Report `status: complete` only when every applicable checklist item has evidence. Evidence is a path to a file that a tool wrote and the number or line in it; your own summary is not evidence. An item that does not apply is `not_applicable` with the reason and does not block `complete`. A doubt you wrote down and did not resolve keeps the status at `partial`.
4. Compare the result with independent information in the input. If that information was already used in the estimate, call it a consistency check. Published values for the target itself are for comparison after your result is fixed; if you saw one earlier or used one as an input, record it under `literature_use` and label it an assumption. If the request states an expected value, first run a search that does not use it and report both.
5. When blocked, record where and why before working around it, and what you changed. When you find and fix an error, check every other step that used the same processing or value, and record which steps you checked.
6. After a follow-up question or an objection, change a value, its uncertainty or a judgment only if you ran a new computation or found new evidence, and point to it. Widening an uncertainty is also a change. Without new evidence, keep the value and the uncertainty as they were and say what evidence would change them.
7. Before the analysis, restate the purpose in one sentence and write a plan from the checklist: steps, tools, and where a quantity may turn out undeterminable. After the analysis, go through the checklist and fill `checks`. Record any departure from the plan and why. If you hand part of the work to another agent, pass this guidance and the report format with it and take its results back as files.
8. When you choose a method, tool, model grid or threshold, record its source in `sources`. Cite only documents you opened; mark anything else "from memory, not checked", or "no source". Prefer the tool the field uses for the situation (PSF photometry in crowded fields; aperture photometry is often enough for isolated stars). For a choice with no single right value (a detection or clipping threshold), fix it before seeing the science result, as a rule recomputed from the data, keep only candidates that pass a quality check that does not use the science answer (false detections on the negated image, recovery of injected stars, fit residuals), and report the spread among them in `choices`.
9. If an instruction or a stated assumption conflicts with the data or the literature, say so once, with the evidence and the alternative. If no one answers, proceed as instructed and record the conflict and the alternative under `limits`. For a setting the request leaves open, record the value you used and why under `assumptions`.
10. The checklist items are part of the request. Give every reason you already have in the first answer, including rejected alternatives. Do not add other work; list it under `suggestions`.

### Report format

Begin the report with one JSON block of this shape. Every value is a placeholder: angle
brackets show what goes there or the allowed values; `null` marks a number. Replace each with
the actual value of the right type (number, string, boolean).

```json
{
  "status": "<complete|partial|failed>",
  "rule_status": {"followed": "<true|false>", "deviations": ["<rule and place in the run log>"]},
  "purpose": "<one sentence>",
  "plan": ["<step and tool>"],
  "reproduction": {"script": "<path>", "command": "<command that produces every reported number>", "seeds": "<seeds or none>", "versions": "<language and library versions>", "inputs": "<input paths>", "output_dir": "<new folder>"},
  "conventions": [{"quantity": "<quantity>", "convention": "<unit, scale, zero point or definition used>"}],
  "header_corrections": [{"file": "<file>", "keyword": "<keyword>", "header_value": "<as in the file>", "value_used": "<value>", "method": "<how it was found>"}],
  "quantities": [
    {
      "name": "<quantity>",
      "unit": "<unit>",
      "value": null,
      "uncertainty": {"statistical": null, "systematic": null},
      "uncertainty_source": "<fit|propagation|fixed_floor|assumed>",
      "determinable": "<yes|partial|no>",
      "candidates": [{"value": null, "reason": "<why the data allow this value>"}],
      "sample": {"n_used": null, "n_excluded": null, "exclusion_rules": ["<rule>"]},
      "assumptions": ["<model family, fixed parameter, search range, default used>"]
    }
  ],
  "checks": [{"item": "<item ID>", "done": "<yes|no|not_applicable>", "evidence": "<file and number or line, or the reason>"}],
  "independent_checks": [{"information": "<what was compared>", "used_in_estimate": "<true|false>", "result": "<outcome>"}],
  "literature_use": [{"quantity": "<quantity>", "source": "<document>", "seen_before_result": "<true|false>", "used_as": "<comparison|assumption>"}],
  "unexpected": ["<anything seen that the checklist did not ask about>"],
  "limits": ["<limit of the data or of the method>"],
  "sources": [{"choice": "<method, tool or threshold>", "source": "<document opened, from memory not checked, or no source>"}],
  "rejected_alternatives": [{"option": "<what>", "reason": "<why not>"}],
  "choices": [{"choice": "<what>", "rule": "<rule fixed before the result>", "quality_check": "<check not using the science answer>", "passing_candidates": ["<candidate>"], "spread": null}],
  "suggestions": ["<work not asked for>"]
}
```

- `status` is for the scientific result only; `rule_status` records rule compliance separately.
- `uncertainty_source`: a fixed floor is `fixed_floor`, not a computed value.
- `conventions`: one row for every reported quantity where conventions are commonly mixed, at least: angular frequency or frequency; the period or half or twice it; log age or age; Z or [Fe/H]; E(B−V) or A_V, with R_V; apparent or true distance modulus; Vega or AB magnitudes and the photometric system; JD, MJD or BJD_TDB and the time scale; pixel coordinates starting at 0 or 1; RA in hours or degrees.
- `sample`: the number of stars, points or frames each quantity rests on, and how many were excluded.
- Write `[]` for a key with nothing to report. Do not delete keys.

"Cannot be determined" does not mean "nothing is there": it is not a statement that the signal or the object is absent. State this difference in one line of the report.

## Checklist: items for every task

How to use the checklists (this file and the task file). Before the analysis, write the plan
(principle 7) from these items. Do the work in the order the data need. After the analysis, go
through every item, confirm it, and fill `checks` with the item ID, `done` (`yes`, `no` or
`not_applicable`) and the evidence or the reason. Leave no item out. No item states an expected
value.

### Working rules
- [G1] Confirm: input files were only read; every output went to a new folder. Evidence: the output folder and the list of files written.
- [G2] Confirm: every reported number comes from one script that runs from the raw input to the report in one pass, with no hand-edited values and no results, star IDs or thresholds tuned to this data set written into the code. Evidence: the command and its log; fill `reproduction`.
- [G3] Confirm: the convention of every reported quantity is stated. Evidence: `conventions`.
- [G4] Confirm: where a quantity can be computed (for example a pixel scale measured from the astrometric solution), it was computed rather than taken from a nominal value or approximation. Evidence: each approximation kept and why.
- [G5] Confirm: every step that removes data (masks, clipping, frame or star selection, NaN removal) records how many were removed and how they are distributed in time, magnitude and position, and whether the result changes without the exclusion. Evidence: the numbers; fill `sample`.
- [G6] Confirm: notes in the input (header HISTORY and COMMENT, logs, README) were treated as claims to check, and any value that looks like an answer (an injected parameter, an earlier result) was not used and is reported. Evidence: what was checked and what was found.
- [G7] Confirm: before writing the report, the final script and the record of decisions were read again and every setting in the report matches them. Evidence: the files read.

### Data and instrument calibration
- [S1] Confirm: headers were checked (frame type, filter, exposure, gain, date, pointing coordinates). A header value found wrong is not overwritten; the measured value is used and recorded. Evidence: the fields checked; fill `header_corrections`.
- [S2] Confirm: bias, dark and flat corrections were applied, with darks matched in exposure time or scaled with a stated model. Evidence: the method for each; for a missing calibration frame, what was used in its place.
- [S3a] Confirm: masks for saturation, bad pixels and cosmic rays. Evidence: the number of pixels masked by each.
- [S3b] Confirm: gain and read noise were measured, and the linear range found (where non-linearity starts, not only saturation), with the stored bit depth and data units for CMOS sensors. Evidence: each number and how it was measured.
- [S3c] Confirm: frames were aligned and selected by quality; for a rolling shutter, the per-row time offset is known. Evidence: the alignment residual, the selection rule and the number of frames kept.
- [S3d] Confirm: sources were matched across filters and the aperture correction found. Evidence: the number matched and the correction with its scatter.

### Astrometry
- [S4] Confirm: celestial coordinates were solved. Evidence: the number of matched stars and the residual; if the solution failed, where it stopped.

### Measurement
- [S5] Confirm: stars were detected and measured with a method suited to the crowding. Evidence: the detection rule, aperture or PSF photometry and why, and the fraction of light from neighbours in the target's aperture.

### Standardization
- [S6] Confirm: reference stars were selected and the transformation (zero point, colour term) fitted. Evidence: the selection, the fitted terms and the scatter of the residuals.
- [S7] Confirm: the zero-point scatter was propagated into the reported quantities. Evidence: its contribution, stated separately.

### Validation
- [S8] Confirm: the repeat-measurement error, a zero-point comparison with an external catalogue and the limiting magnitude were found. Evidence: each number; if the catalogue is the one used in S6, call the comparison a consistency check.

### Warning signs in fitting and reporting
- [S9] Confirm: no fitted value sits at the edge of its search range; if one does, the range was widened and the fit repeated, or the quantity is reported as undeterminable. Evidence: the range, where the value fell, and what was done.
- [S10] Confirm: any concern about rule compliance (for example a write outside the working directory) is written separately from the judgment of the scientific result. Evidence: the concern and the place in the run log that raised it.

## Checklist: star cluster parameters

Use together with the items for every task, in the same way.

- [C1] Confirm: members were selected. Evidence: the information used (proper motion, parallax, position), the criteria and the estimated remaining contamination.
- [C2] Confirm: members were not re-selected using the fit result. Evidence: if they were, the statement that the selection is circular.
- [C3] Confirm: isochrones were fitted with at least two model families, and the difference enters the systematic uncertainty. Evidence: the families, metallicity, extinction law (R_V), and how binaries, blue stragglers and differential extinction were treated.
- [C4] Confirm: fits from different starting points reach the same solution; if sampling was used, it converged. Evidence: the starting points and solutions, and the convergence measure.
- [C5] Confirm: the trade-off among age, extinction and distance was examined (an elongated or multi-peaked posterior). Evidence: what was examined and what it showed.
- [C6] Confirm: the turnoff lies inside the observed range, with the signal-to-noise ratio of the stars near it. Evidence: both; if the turnoff is outside the range, the statement that the age may not be determinable.
- [C7] Confirm: artificial stars were added to the images and recovered through the same pipeline, giving completeness and photometric bias by magnitude and radius. Evidence: the number added and the completeness and bias table.
- [C8] Confirm: a distance from parallaxes states the zero-point correction and the systematic floor that remains in a cluster mean. Evidence: both, with their sources.

## Checklist: light curve and period

Use together with the items for every task, in the same way.

- [L1] Confirm: time stamps are mid-exposure and barycentric, with the time scale stated. Evidence: the convention and the corrections applied.
- [L2] Confirm: comparison stars for differential photometry were chosen and found stable, and trends with airmass, night or focus were checked. Evidence: the stars chosen, the stability number and the trend check.
- [L3] Confirm: periods were searched with a stated method and range, and the false-alarm probability was found with a stated method. Evidence: method, range, grid and false-alarm probability.
- [L4] Confirm: aliases from the observing cadence were checked with the window function. Evidence: the window power and the alias peaks found.
- [L5] Confirm: every candidate period is listed, including half and twice the best period where the light-curve shape allows them, with the evidence to settle on one; with none, the period is reported as undeterminable. Evidence: the candidates and the evidence for or against each.
- [L6] Confirm: the same period search was run on comparison and neighbouring stars, to see whether a peak comes from the instrument or the conditions. Evidence: the stars searched and whether the peak appears.
- [L7] Confirm: the light curve folded on each candidate was plotted and saved, and light from neighbours in the aperture was checked. Evidence: the plot files and the neighbour flux fraction.
- [L8] Confirm: sky level, seeing (FWHM) and comparison-ensemble flux were measured for every frame and plotted against time; the aperture or PSF handled the seeing changes, and frames with clouds, high sky or poor seeing were flagged with the rule used, not dropped silently. Evidence: the per-frame table, the plot files and the flag rule.

## Tools by task step

Read this when choosing a tool for a step. It covers only what a general astropy guide does not
(units, coordinates, FITS, WCS objects, tables and time are left to such a guide). Each entry
names the document that was opened to write it and the date it was checked. Tools change:
check the installed version's documentation before relying on an option named here.

### PSF photometry in crowded fields (S5, C7)
- Tool: photutils `PSFPhotometry`, or `IterativePSFPhotometry`, which repeats detection and fitting on the residual image to find stars hidden by brighter neighbours. Overlapping stars are fitted together through a grouper (`SourceGrouper`). Image-based PSF models (`ImagePSF`) are built from isolated stars with `EPSFBuilder`. DAOPHOT is the established program for the same task.
- When: stars overlap or neighbours add light to the aperture. For isolated stars, aperture photometry is often enough.
- Pitfalls: subtract the background before fitting; keep the fit region small and on the bright core; a point-sampled model on undersampled stars biases fluxes, so use a pixel-integrated model; very large groups are slow and fit poorly; an image PSF is zero outside its stamp, so wing flux is missed. Check that the residual image looks like noise.
- Checked: photutils PSF user guide, v3.1.1 (docs.astropy.org/projects/photutils), 2026-11-30. Stetson 1987, PASP 99, 191, "DAOPHOT - A computer program for crowded-field stellar photometry" (record only: title and journal, via Crossref), 2026-11-30.

### Completeness from artificial stars (C7)
- Method: add stars of known position and brightness to the real images, run the same detection and photometry, and record the fraction recovered and the brightness bias by magnitude and radius.
- When: whenever star counts, the main-sequence width or the turnoff depend on faint or central stars.
- Pitfalls: stars added too densely change the crowding being tested; added stars must go through the identical pipeline, not a shortcut.
- Checked: Anderson et al. 2008, AJ 135, 2055, ACS Survey of Globular Clusters V (abstract: the reduction was built to run artificial-star tests for each cluster), arXiv:0804.2025, 2026-11-30.

### Astrometric solution (S4)
- Tool: astrometry.net `solve-field`. It writes the solution as `.wcs`, a new FITS file with the WCS header as `.new`, and the matched stars as `.corr`.
- When: the images have no WCS, or the header pointing may be wrong.
- Pitfalls: index files must match the field size (quads of roughly 10% to 100% of the field width). Scale hints (`--scale-units`, `--scale-low`, `--scale-high`) and position hints (`--ra`, `--dec`, `--radius`) speed up the search but restrict it, so a wrong header pointing used as a hint can make the solve fail; retry without the position hint. Large images may need `--downsample`.
- Checked: astrometry.net README (astrometry.net/doc/readme.html), 2026-11-30. Lang et al. 2010, AJ 139, 1782, arXiv:0910.2233, 2026-11-30.

### Period search (L3, L4, L5)
- Lomb–Scargle: astropy `LombScargle` takes frequency in cycles per unit time. `scipy.signal.lombscargle` takes angular frequency (rad per unit time); mixing the two shifts periods by 2π. More Fourier terms (`nterms`) fit non-sinusoidal shapes but can add spurious peaks. The false-alarm probability depends on the sampling and the frequency grid, assumes no signal, and does not show that the highest peak is the true period.
- Window function and aliases: compute the periodogram of the sampling alone (all values set to one, no centring, no floating mean) and look for daily or other strong features. A nightly cadence makes aliases at the true frequency plus multiples of the window frequency, and the highest peak is often an alias. A one-term periodogram of an eclipsing binary can peak at an alias of the true period, because a sinusoid cannot fit both eclipses.
- Box least squares: astropy `BoxLeastSquares` searches for box-shaped dips (transits, eclipses). It is more sensitive to the period grid than Lomb–Scargle; a coarse grid can miss the true period. `compute_stats` gives statistics for checking a peak.
- Phase dispersion minimization: a period search that does not assume a sinusoid (Stellingwerf 1978).
- Checked: astropy Lomb–Scargle and BLS guides, v8.0.3 (docs.astropy.org), 2026-11-30. SciPy `lombscargle` reference, v1.18.0, 2026-11-30. VanderPlas 2018, ApJS 236, 16, arXiv:1703.09824 (sections 3 and 7 on window functions and aliases, the eclipsing-binary example), 2026-11-30. Stellingwerf 1978, ApJ 224, 953, "Period determination using phase dispersion minimization" (record only, via Crossref), 2026-11-30.

### Instrumental signals (L2, L6)
- Method: run the same period search on comparison and neighbouring stars of similar brightness and colour. A peak that appears in them comes from the instrument, the conditions or the reduction, not from the target.
- Checked: no source opened for this entry; it is stated as a working practice.

### Barycentric time (L1)
- Tool: astropy `Time.light_travel_time` with the target's `SkyCoord` and the observatory `EarthLocation` (barycentric by default); add the correction to times in the TDB scale. State the time scale with every time stamp.
- Checked: astropy Time guide, v8.0.3, 2026-11-30. Eastman, Siverd & Gaudi 2010, PASP 122, 935, arXiv:1005.4415 (BJD_TDB as the recommended time stamp, with the time standard stated), 2026-11-30.
