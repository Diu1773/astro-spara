# rerun: re-run a frozen pipeline and decide use, hold or closer check

`rerun.py` runs a frozen analysis pipeline, with its processing unchanged, on the original input and on data sets with
known values. It writes one card (JSON) with the verdict:

- `hold`: the pipeline does not run with one command, does not reproduce its own result, gives the same numbers on
  other data, changes itself while running, or contains values of the original result written into the code.
- `use`: none of the above, and every known quantity on every data set is recovered within the thresholds.
- `closer_check`: otherwise (a known quantity missed or missing, or no known values given).

Settings (the command, folder names, result file, tolerances, recovery limits) are in `thresholds.json`.
Only the standard library is used. The launcher can be replaced, so a runner that starts programs under another
account can use the same staging and decision.

```
python rerun.py --pipeline PIPELINE_DIR --original RESULT.json --own INPUT_DIR \
                --data DATA1 --known KNOWN1.json [--data DATA2 --known KNOWN2.json] --out card.json
```

Tests: `python -m pytest test_rerun.py`.
