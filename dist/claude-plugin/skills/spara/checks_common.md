# Checklist: items for every task

How to use the checklists (this file and the task file). Before the analysis, write the plan
(principle 7) from these items. Do the work in the order the data need. After the analysis, go
through every item, confirm it, and fill `checks` with the item ID, `done` (`yes`, `no` or
`not_applicable`) and the evidence or the reason. Leave no item out. No item states an expected
value.

## Working rules
- [G1] Confirm: input files were only read; every output went to a new folder. Evidence: the output folder and the list of files written.
- [G2] Confirm: every reported number comes from one script that runs from the raw input to the report in one pass, with no hand-edited values and no results, star IDs or thresholds tuned to this data set written into the code. Evidence: the command and its log; fill `reproduction`.
- [G3] Confirm: the convention of every reported quantity is stated. Evidence: `conventions`.
- [G4] Confirm: where a quantity can be computed (for example a pixel scale measured from the astrometric solution), it was computed rather than taken from a nominal value or approximation. Evidence: each approximation kept and why.
- [G5] Confirm: every step that removes data (masks, clipping, frame or star selection, NaN removal) records how many were removed and how they are distributed in time, magnitude and position, and whether the result changes without the exclusion. Evidence: the numbers; fill `sample`.
- [G6] Confirm: notes in the input (header HISTORY and COMMENT, logs, README) were treated as claims to check, and any value that looks like an answer (an injected parameter, an earlier result) was not used and is reported. Evidence: what was checked and what was found.
- [G7] Confirm: before writing the report, the final script and the record of decisions were read again and every setting in the report matches them. Evidence: the files read.

## Data and instrument calibration
- [S1] Confirm: headers were checked (frame type, filter, exposure, gain, date, pointing coordinates). A header value found wrong is not overwritten; the measured value is used and recorded. Evidence: the fields checked; fill `header_corrections`.
- [S2] Confirm: bias, dark and flat corrections were applied, with darks matched in exposure time or scaled with a stated model. Evidence: the method for each; for a missing calibration frame, what was used in its place.
- [S3a] Confirm: masks for saturation, bad pixels and cosmic rays. Evidence: the number of pixels masked by each.
- [S3b] Confirm: gain and read noise were measured, and the linear range found (where non-linearity starts, not only saturation), with the stored bit depth and data units for CMOS sensors. Evidence: each number and how it was measured.
- [S3c] Confirm: frames were aligned and selected by quality; for a rolling shutter, the per-row time offset is known. Evidence: the alignment residual, the selection rule and the number of frames kept.
- [S3d] Confirm: sources were matched across filters and the aperture correction found. Evidence: the number matched and the correction with its scatter.

## Astrometry
- [S4] Confirm: celestial coordinates were solved. Evidence: the number of matched stars and the residual; if the solution failed, where it stopped.

## Measurement
- [S5] Confirm: stars were detected and measured with a method suited to the crowding. Evidence: the detection rule, aperture or PSF photometry and why, and the fraction of light from neighbours in the target's aperture.

## Standardization
- [S6] Confirm: reference stars were selected and the transformation (zero point, colour term) fitted. Evidence: the selection, the fitted terms and the scatter of the residuals.
- [S7] Confirm: the zero-point scatter was propagated into the reported quantities. Evidence: its contribution, stated separately.

## Validation
- [S8] Confirm: the repeat-measurement error, a zero-point comparison with an external catalogue and the limiting magnitude were found. Evidence: each number; if the catalogue is the one used in S6, call the comparison a consistency check.

## Warning signs in fitting and reporting
- [S9] Confirm: no fitted value sits at the edge of its search range; if one does, the range was widened and the fit repeated, or the quantity is reported as undeterminable. Evidence: the range, where the value fell, and what was done.
- [S10] Confirm: any concern about rule compliance (for example a write outside the working directory) is written separately from the judgment of the scientific result. Evidence: the concern and the place in the run log that raised it.
