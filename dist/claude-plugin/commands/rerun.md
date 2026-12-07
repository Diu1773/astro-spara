---
description: Re-run a frozen analysis pipeline on data with known values and write a use, hold or closer-check card. Run it in a session that did not do the analysis.
argument-hint: "--pipeline DIR --original RESULT.json --own DATA_DIR --data DATA_DIR --known KNOWN.json --out CARD.json"
---

Arguments: $ARGUMENTS

First check that this session did not carry out the analysis being checked. If it did, stop and
tell the person to open a new session for this step: the agent that did the analysis must not
re-run or judge its own pipeline, and the known values must stay where that agent cannot read them.

Then run the re-run tool shipped with this plugin, with the arguments as given:

    python "${CLAUDE_PLUGIN_ROOT}/tools/rerun/rerun.py" $ARGUMENTS

The tool copies the frozen pipeline into a fresh folder for each data set, runs its one command,
checks that the original result reproduces, looks for numbers copied into the code, compares the
values on the data with known values, and writes one card with the verdict (use, hold or closer
check) and every step that led to it. Report the verdict and the steps from the card. Do not
change the pipeline, the data or the thresholds file. Making the data with known values (adding
signals with known parameters to the person's own frames or time stamps) is a separate step and
is not done by this command.
