---
name: spara
description: Judgment principles, report format and confirm-after checklists for astronomical data analysis handed to an agent (star cluster parameters from imaging, light curves and periods). Use when planning, carrying out or reporting such an analysis.
---

# Astronomy analysis delegation

spara 0.9.0-rc (development version, not frozen)

Apply the core below to every astronomical analysis task. Before the analysis, read `checks_common.md` and the checklist for the task in this folder (`checklist_cluster.md` for star cluster parameters, `checklist_lightcurve.md` for light curves and periods); confirm each item after the step and record its evidence. When choosing a tool for a step, read `tools.md`.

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
