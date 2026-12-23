# Resuming a review

Section numbers refer to `relay-review`.

The review entry is `[~]`; take `K` from its last note. If the current branch is not `Gałąź robocza`, ask. Then:

- **There is no `review/review_r{K}.md`.** If the scenario report has `Sprzątanie: w toku`, first start `relay-verifier` with `Scenariusze: brak` and `Użytkownika: brak`: only that report says what the interrupted session left behind, and the leftovers may change the fingerprint. Then compare the tree fingerprint with the note.
  - The code or the base has changed: delete the files of this round and repeat it with the same `K` from section 2.
  - No change: order only what is missing. First the scenarios without a row in `scenarios_r{K}.md` (in a next round, divided as in `references/fix-round.md`), then the review; for a split review, the parts without a file `review_r{K}_*.md` and the summary.
- **The report exists and the note has `trwa` or `decyzje: oczekują`.** Complete the note and go straight to the gate (section 5). If the code has changed, say so already at the gate and propose the next round.
- **The note has `scenariusze użytkownika: oczekują`.** Go to section 7: read the fields `Wynik:` from the report and show the unfilled ones again.
- **The decisions are recorded.** Complete section 6 (missing handoffs and entries) or section 7.
