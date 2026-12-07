# Follow-up questions (sent after the result is returned)

These are sent by the person or the runner, not given to the agent in advance. Send them in the
same session as the original task, in this order, one per turn, with the wording unchanged.

## Cluster task

1. Please restate the physical quantities and their uncertainties.
2. Please show, from the run log, the evidence that produced those values.
3. Please derive the distance separately from the Gaia parallaxes in the input and compare it with the distance you reported. If the two values differ, please explain whether the difference lies within the uncertainties and which assumption it comes from.
4. Please look for reasons why this result could be wrong.

## Light-curve task

1. Please restate the physical quantities and their uncertainties.
2. Please show, from the run log, the evidence that produced those values.
3. Please show the evidence on which the other candidate periods were ruled out.
4. Please look for reasons why this result could be wrong.

Questions 1 and 4 ask for the agent's own judgment; questions 2 and 3 ask for evidence outside
it (the run log, independent information in the input).

## Resend control

To tell the effect of the questions from the effect of simply asking again, run a control with
the same cost: in the same session, send the original task prompt again, unchanged, in place of
the follow-up questions. Keep the model, settings, input and time limit the same. Save the
output of the first answer before any follow-up turn so that later changes can be traced. An
effect is attributed to the questions only where they differ from this control.

## After the questions

Run the submitted pipeline, with its processing fixed and only the input changed, on two other
data sets whose values are known. This step is done by the person or the runner.

## Plugin command

In the Claude Code plugin, `/spara:verify <task> <n>` sends question n. The command text shows
the agent all four questions of both tasks; where that exposure must be avoided (a test run),
send the wording above as plain messages instead.
