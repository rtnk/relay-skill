# Loop safeguards

- **Third return.** In addition to the question, show the history of the step's returns from `run.md` and ask about the direction: continue, split the step, „korekta planu” or stop. The decision resets the counter; record it in `run.md`. For a split, record it in „Decyzje” and in „Przebieg” of the step; the runner will return `CZĘŚCIOWY`.
- **Second split.** Before the next step, ask whether to continue or to do „korekta planu”.
- **No valid „Wynik kroku”.** Make sure that the subagent is no longer running, record `BRAK WYNIKU` and start the same step once more. If the step is already `[x]`, the runner will only reconstruct the result. If it is open, first write „sesja przerwana” in „Przebieg” with the list of its files (determined as in `references/skip-step.md` of the contract, point 1). The second time in a row, treat it as a blocker.
- **Third round.** At the decision gate, also ask about the direction: further fixes, accept the findings, „korekta planu” or stop. For a correction, record the decisions about the findings, set the review entry back to `[ ]` and the plan to `w toku`, then do point 5 of the loop.
