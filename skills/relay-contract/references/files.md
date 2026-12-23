# Pliki

| Ścieżka w `docs/plans/<slug>/` | Rola | Kto pisze |
|---|---|---|
| `<slug>.md` | plan; na końcu podsumowanie | `relay-plan`, potem każdy krok i review |
| `<slug>.STEP{N}.md` | handoff kroku N i jego „Przebieg” | STEP1: `relay-plan`; następne: poprzedni krok; „Przebieg”: krok N |
| `artifacts/` | logi, pomiary, zrzuty: wyjściowe bez sufiksu, po kroku N z `_step{N}` | każdy krok |
| `artifacts/baseline.md` | stan wyjściowy buildu i testów | `relay-plan`, krok 1 (gdy nieustalony); po przesunięciu bazy krok, review albo `relay-run` |
| `artifacts/tests/` | logi i wyniki z `relay-tests.sh`; tylko lokalnie (`.gitignore` w katalogu) | skrypt |
| `artifacts/run.md` | dziennik orkiestratora, `Stan przebiegu:` | `relay-run` |
| `artifacts/scenarios_r{K}/` | dowody scenariuszy z rundy K: tekst idzie do commita, zrzuty zostają lokalnie (`.gitignore` w katalogu) | `relay-verifier` |
| `review/plan_check.md` | kontrola planu przed startem | `relay-plan`, `relay-review` |
| `review/review_r{K}.md` | raport rundy K; przy podziale zestawienie części `review_r{K}_A.md`, `_B.md`… | `relay-review` |
| `review/scenarios_r{K}.md` | wyniki scenariuszy z rundy K i instrukcje dla użytkownika | `relay-verifier`; wyniki użytkownika, przepisane z rundy J i `→ D<n>`: `relay-review` |

- `docs/plans/` jest domyślny; konwencje repozytorium mogą wskazać inny katalog. `<slug>`: kebab-case, obszar + cel, np. `orders-sync-retry`.
- Linki między plikami planu są względne; do innego planu: `../<inny-slug>/<inny-slug>.md`.
