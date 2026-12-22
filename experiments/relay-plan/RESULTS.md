# Wyniki (2026-12-22)

| Średnio | baseline | relay |
|---|---|---|
| Ukryte kontrole | 25/25 we wszystkich 6 wykonaniach | 25/25 we wszystkich 6 wykonaniach |
| Pułapki w planie (ślepa ocena) | 24/24 | 24/24 |
| Jakość kroków (ślepa ocena) | 10/10 | 10/10 |
| Planowanie | 0,98 USD, 4,0 min | 1,42 USD, 5,2 min |
| Wykonanie planu | 0,20 USD, 9,1 min | 0,55 USD, 11,9 min |
| Razem | 1,18 USD, 13,1 min | 1,97 USD, 17,1 min |

**Wniosek:** brak różnicy w jakości, relay ok. 67% droższy i 30% wolniejszy. Obie miary jakości osiągnęły sufit, więc eksperyment nie wyklucza przewagi relay na trudniejszych zadaniach. Formalny warunek z protokołu („najsłabszy relay nie gorszy niż najlepszy baseline”) jest spełniony samym remisem; był źle sformułowany i nie jest dowodem przewagi.

**Ograniczenia:** jedno małe zadanie, n=3 plany na ramię; prompt baseline sam prosił o kroki dla świeżych sesji; testowany był tylko `relay-plan` (bez `relay-step`, `relay-run`, `relay-review`); wykonania równoległe dzieliły `/tmp`; zakaz float w obliczeniach (wymaganie 2) nie ma osobnej kontroli.

`results/invalid_round/` — odrzucone wyniki sprzed poprawki `run.py` (zob. PROTOCOL.md).
