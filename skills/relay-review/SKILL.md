---
name: relay-review
description: Zamyka sztafetę relay planu docs/plans/{slug}/{slug}.md - zleca niezależny review subagentowi relay-reviewer, zapisuje raport w review/, a po decyzji użytkownika dopisuje do planu „Podsumowanie” albo dodaje kroki poprawek. Frazy - "zrób review planu X", "podsumuj plan X", "zamknij plan X", "zamknij relay", "relay-review", albo plan ze statusem „gotowy do review”.
---

# relay-review — niezależny review i podsumowanie

Najpierw załaduj skill `relay-contract`.

Ten skill działa w **sesji głównej** — subagent nie może uruchomić kolejnego subagenta. Jeśli działasz jako subagent, zatrzymaj się i zwróć: „review wymaga sesji głównej”. Wywołuje go użytkownik albo orkiestrator `relay-run` (sekcja „Wywołanie z relay-run”).

Review ocenia wynik niezależnie od narracji wykonawców: agent dostaje plan i diff, a nie twoje wnioski.

Katalog planu to `docs/plans/<slug>/`; ścieżki niżej są względem niego.

## Procedura

1. **Sprawdź gotowość.** `Status planu: gotowy do review`, wszystkie kroki realizacyjne `[x]` albo `[-]`. Inaczej — opisz, czego brakuje, i zapytaj. Ustaw `Status planu: w review`. Runda `K` = liczba plików `review/review_r*.md` + 1.

2. **Zleć review** agentowi `relay-reviewer`. Prompt zawiera wyłącznie:
   - ścieżkę planu (`docs/plans/<slug>/<slug>.md`) i `Bazowy SHA`,
   - numer rundy; dla K > 1 także ścieżkę poprzedniego raportu (`review/review_r{K-1}.md`) i polecenie „sprawdź poprawki znalezisk i regresję”.

   Nie dołączaj własnych ocen, streszczeń kroków ani hipotez.

3. **Zapisz raport** bez zmian do `review/review_r{K}.md` (utwórz `review/`, jeśli go nie ma).

4. **Bramka: decyzja użytkownika.** Pokaż werdykt oraz znaleziska blokujące i istotne. Dla każdego zapytaj (numerowane): poprawić teraz, zaakceptować czy odłożyć. Zapisz odpowiedzi w „Decyzje” z odsyłaczem do raportu.

5. **Są poprawki** → dopisz w „Kolejność prac” kroki `N+1…` przed „Review i podsumowanie” (zakres = ID znalezisk), napisz ich handoffy `<slug>.STEP{N+1}.md`… (pierwszy z `Handoff: gotowy`, kolejne jako szkice), ustaw `Status planu: w toku`. Zakończ poleceniem startu: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N+1}.md`.

6. **Bez poprawek** → dopisz do planu sekcję „Podsumowanie”:
   - zmiany w krokach 1..N (z not w „Kolejność prac”),
   - cele osiągnięte lub nie — z dowodami z raportu (przed → po, gdzie da się zmierzyć),
   - odchylenia od planu i decyzje użytkownika,
   - znaleziska zaakceptowane i odłożone, z linkami do raportów w `review/`,
   - co zostało poza zakresem, proponowane dalsze kroki,
   - pułapki z „Środowisko i pułapki”, które warto przenieść do konwencji repozytorium — jako propozycja, bez zmiany tych plików.

   Oznacz „Review i podsumowanie” jako `[x]` i ustaw `Status planu: zakończony`.

7. **Zakończ:** werdykt, link do raportu i podsumowania, propozycja komunikatu commita z pytaniem, czy commitować. Commit tylko na prośbę użytkownika.

## Review pośredni

Po ryzykownym kroku można zlecić rundę review przed końcem planu: pomiń wymóg „wszystkie kroki `[x]`” z punktu 1 i punkt 6. Raport trafia do `review/` jak każdy inny. Po rundzie status planu wraca do `w toku`.

## Wywołanie z relay-run

- Bramka z punktu 4 zostaje — orkiestrator zadaje ją użytkownikowi.
- Punkt 5: zamiast polecenia startu wróć do pętli orkiestratora — nowe kroki realizuje `relay-runner`.
- Punkt 7: commit wg polityki ustalonej na starcie `relay-run`, bez osobnego pytania (chyba że polityka to „pytaj”). Wynik rundy dopisz do `artifacts/run.md`.
