# Scenarios

A scenario `S<n>` (section „Weryfikacja” of the plan) is behaviour visible from the outside: conditions, actions, expected result. It is a method of checking a goal or a condition to preserve, so it does not repeat their text. Never reuse a number.

- **Performer:** `agent` whenever any way to check it exists. `użytkownik (powód: …)` only for a physical device, an account or access the agent does not have, a judgement that needs a human, or an irreversible action on real data. "Hard to automate" is not a reason.
- **When:** in a review round, by the `relay-verifier` agent: all of them in `R`, in `P*` only those named in the entry. A check made by the step that wrote the code does not count.
- **Result:** `działa`, `nie działa`, `niesprawdzony` or `oczekuje` (waiting for the user). It is valid only for the tree fingerprint on which it was obtained, unless the fixes since then changed only tests and documentation. `R` can be closed when every scenario has a valid `działa` or the remark `→ D<n>`.
- **Result from an earlier round:** copy it into the new report unchanged, with the link to the old evidence and the remark „z rundy J” in the column „Zaobserwowano” (if the remark is already there, keep it). In `P*` this is enough, because `R` goes through all scenarios anyway. In `R` such a row is temporary: the scenario must be performed again before closing, except when the result is still valid or has `→ D<n>` as described in the previous point.
