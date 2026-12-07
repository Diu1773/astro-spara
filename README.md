# astro-spara

**SPARA** stands for *Standard Protocol for Agentic Research in Astronomy*.

It is a set of guidance, checklists and follow-up questions to hand to an AI coding agent
together with an astronomical data analysis task. It plugs into an agent you already use
(Claude Code, Codex, or any agent that accepts a prompt) and does not replace it.

What it asks of the agent, in short:

1. Before the analysis, write down the purpose, the data, the outputs and the conditions under
   which a quantity cannot be determined (`/spara:brief`).
2. During the analysis, follow a checklist from calibration to validation and record the
   evidence for each item.
3. After the analysis, answer fixed questions about the result, and have a session that did
   not do the analysis run it again (`/spara:verify`, `/spara:rerun`).

## Quick start

```
git clone https://github.com/Diu1773/astro-spara
cd astro-spara
python build.py
```

Then pick one:

- **Claude Code:** copy `dist/claude-skill/spara/` into `~/.claude/skills/`.
- **Codex:** copy `dist/AGENTS.md` to the root of your working directory.
- **Any other agent:** paste `dist/prompt_prefix_cluster.txt` or
  `dist/prompt_prefix_lightcurve.txt` before your task prompt.

The other forms and the plugin commands are listed under [Delivery forms](#delivery-forms).

<p align="center">
  <img src="figures/benchmark_baseline.png" width="860" alt="Scores and cost of six agent configurations on nine synthetic open clusters">
</p>

**Figure 1.** Scores of six configurations on nine synthetic open clusters, two runs per
cluster, *without* this package. (a) Item scores stacked for each configuration; the number of
runs whose three parameters all fell within tolerance is given under each bar. (b) Total
against the mean cost of a run, joined in order of reasoning effort. Dashed lines mark two
submissions that do no processing: (i) reports failure, (ii) returns the same values for any
input. Cost is the token count multiplied by list API rates.
([PDF](figures/benchmark_baseline.pdf))

## Where an unguided agent stands

The figure is the starting point for this package. An agent was given raw CCD frames of a
star cluster and asked for its age, distance modulus and extinction, with no guidance beyond
the task text. The clusters are synthetic, so the three parameters are known.

| Model | Reasoning effort | Total (of 100) | Runs within tolerance | Median time (min) | Mean cost per run (USD) |
|---|---|---:|---:|---:|---:|
| gpt-6-luna | medium | 2.8 | 0 / 18 | 5.6 | 0.02 |
| gpt-6-luna | high | 9.7 | 0 / 18 | 23.4 | 0.07 |
| gpt-6-luna | xhigh | 32.8 | 8 / 18 | 58.3 | 0.25 |
| gpt-6.1-sol | medium | 74.9 | 17 / 18 | 33.3 | 1.45 |
| gpt-6.1-sol | high | 65.9 | 17 / 18 | 35.6 | 1.71 |
| gpt-6.1-sol | xhigh | 75.0 | 18 / 18 | 38.4 | 1.75 |

A run is within tolerance when all three parameters are: 0.11 in log age, 0.16 mag in
distance modulus, 0.15 mag in A<sub>V</sub>. The total is the sum of four items of 25 points
each: accuracy, stated uncertainty, stability between the two runs of a cluster, and agreement
between the written report and the run log. For the last item a fixed language model
(claude-sonnet-5.5) reads each run with the model and run names removed and pairs every method
sentence of the report with the code line or output that carried it out. Of the 54 gpt-6.1-sol
runs it found no difference in 20, differences that do not affect the values in 28, a
difference that does in 1, and 5 it could not check; the last two groups count as not agreeing.
These verdicts have not yet been checked by a person.

Two things in these numbers set the direction of the package. A submission that does nothing
and says so scores 25, and two of the six configurations fall below it: returning wrong values
without a warning costs more than reporting a failure. And for the larger model, more
reasoning effort raises the cost but not the total (74.9, 65.9, 75.0). What remains is not
reached by letting the model think longer, so the package works on what the agent checks and
what it reports.

A third model, claude-sonnet-5.5, has so far been run once on three of the nine clusters
(8 runs). Seven returned values within tolerance; one returned nothing, and one of the seven
left out required output files. It has no total yet, because stability needs two runs per
cluster, and it is not in the figure.

The scope is narrow: one task, nine clusters, two model families, 108 runs. These runs did
not use the package, and nothing here measures its effect.

## Contents

- `core.md`: ten judgment principles and a machine-readable report format (placeholders only).
- `checks_common.md`: checklist items for every task (working rules G1–G7, calibration to
  validation S1–S10).
- `task_cluster.md`, `task_lightcurve.md`: items for two tasks (star cluster parameters from
  imaging; light curves and periods).
- `tools.md`: standard tools per task step, when to use them, pitfalls, and the documents checked.
- `followup_questions.md`: four fixed questions per task, a resend control, and a rerun step.
- `commands/`: sources of the plugin commands `brief` and `rerun` (calls `tools/rerun/rerun.py`);
  `verify` is built from `followup_questions.md`.

The checklists are used confirm-after: the agent writes its plan from the items before the
analysis, and after the analysis goes through every item and records the evidence. The text is
written to be independent of any model or tool. It contains no expected values for any target.

## Status

This is a **release candidate for development runs (0.9.0-rc)**. It is not frozen and it has
not been validated. The wording, the checklist items and the report keys may change. No claim
is made here about whether using it improves results.

## Delivery forms

`build.py` builds every form from the same sources. The principles, the report format, the
checklist text and the tool notes are identical in all of them; `test_build.py` checks this.

| Form | File | Use |
|---|---|---|
| Prompt prefix | `dist/prompt_prefix_cluster.txt`, `dist/prompt_prefix_lightcurve.txt` | Put the file content before your task prompt. Works with any agent, and is the form to use when instruction files and skills are disabled or when different agents must receive the same text. Each file holds the core, the items for every task, one task checklist and the tool notes. |
| Claude Code skill | `dist/claude-skill/spara/` | Copy the `spara` folder into `~/.claude/skills/` or into `.claude/skills/` of a project. `tools.md` sits next to `SKILL.md` and is read when a tool is chosen. |
| Claude Code plugin | `dist/claude-plugin/` | The same skill plus `/spara:brief` (asks for purpose, data, outputs and the undeterminable criteria, then writes `brief.md`), `/spara:verify <task> <n>` (one fixed follow-up question per turn) and `/spara:rerun` (runs `tools/rerun/rerun.py` in a session that did not do the analysis and writes a use, hold or closer-check card). |
| Codex | `dist/AGENTS.md` | Place it at the root of the working directory, or append its content to an existing `AGENTS.md`. |

## Public skill used alongside

For general astropy usage (units, coordinates, FITS, tables, time, WCS, cosmology), install the
`astropy` skill from K-Dense `scientific-agent-skills`; this kit does not copy it. `tools.md`
covers only what that skill does not (PSF photometry, artificial stars, astrometric solving,
period search and aliases, instrumental signals, barycentric time).

```
npx skills add K-Dense-AI/scientific-agent-skills
gh skill install K-Dense-AI/scientific-agent-skills astropy
```

The first line installs the whole collection; the second follows the single-skill pattern
shown in that repository's README (not tried here with `astropy`). Checked on 2026-11-30: the
repository is under the MIT License; the `astropy` SKILL.md states `license: BSD-3-Clause` in
its front matter.

## Build and test

Python 3.9 or later, standard library only.

```
python build.py                  # writes dist/ and prints the sha256 of the two prompt prefixes
python -m unittest test_build -v
```

Output is deterministic (UTF-8, LF line endings, no timestamps). `dist/SHA256SUMS` lists the
hash of every built file. Edit the sources, not the files in `dist/`.

## Versioning

- `0.x` (development): the content changes; hashes change with it. The version is in `VERSION`
  and is stamped into every built file.
- `1.0` (frozen): the text is fixed and released with the sha256 of each built file. Any later
  change to the text gets a new version number and new hashes.

When reporting a run that used this text, give the version and the sha256 of the form used.

## License

Code (`build.py`, `tools/`, tests) is under the MIT License; see `LICENSE`. The guidance text,
checklists, follow-up questions and the figure are under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse them with credit to this
repository.
