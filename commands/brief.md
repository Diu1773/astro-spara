---
description: Ask the person for the purpose, data, outputs and the undeterminable criteria of an astronomical analysis, then write a task brief. Does not start the analysis.
argument-hint: "[optional short description of the analysis]"
---

Write a task brief for an astronomical data analysis before any analysis starts. The person's
first description, if given: $ARGUMENTS

Ask the questions below one at a time, in this order, and wait for each answer. Do not open,
modify or analyse the data while asking, except to list file names when the person asks you to.

1. Purpose: why is this analysis being done, and what will the result be used to decide?
2. Data: which files or folders, what they contain (instrument, filters, dates, target), and which of them must not be changed.
3. Outputs: which quantities, in which units and conventions, and in which files.
4. Undeterminable: when should a quantity be reported as "cannot be determined" rather than given a value? What would make the result unusable for the purpose?
5. Shortcuts not allowed: for example taking catalogue values in place of measurements, or using published values for this target before the result is fixed.
6. Limits: time, computing, network access, and anything already known to be wrong in the data.

If an answer conflicts with another answer or with what the file names show, say so once with
the evidence and ask which to follow. If the person does not answer a question, write
"not stated" for it; do not fill it with a default.

Then write `brief.md` in a new folder named by the person (ask if not given) with one section
per question, the person's answers in their words, and a last section "Open points" listing
every "not stated" item and every conflict. Show the brief and stop. The analysis starts only
when the person asks for it, using the spara skill.
