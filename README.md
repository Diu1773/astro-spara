# spara

Guidance text to hand to an AI agent together with an astronomical data analysis task, a
command that writes a task brief before the analysis, and fixed questions to send after the
agent returns its result. It consists of:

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

Not chosen yet. The author will select a license before release; until then no license is
granted.
