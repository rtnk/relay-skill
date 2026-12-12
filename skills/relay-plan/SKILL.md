---
name: relay-plan
description: Planuje wieloetapową zmianę, która nie zmieści się w jednej sesji agenta - analizuje kod i tworzy katalog docs/plans/{slug}/ z planem {slug}.md, handoffami {slug}.STEP{N}.md (STEP1 gotowy, kolejne jako szkice) oraz folderami artifacts/ i review/, dla sztafety (relay) świeżych sesji zakończonej niezależnym review. Frazy - "przygotuj plan z handoffami", "rozpisz na kroki dla kolejnych agentów", "zaplanuj to etapami", "zrób z tego relay", "rozpisz jako sztafetę", "relay-plan"; także istniejący plan bez handoffów. Nie używaj dla zmian mieszczących się w jednej sesji.
---

# relay-plan — plan i handoffy dla sztafety świeżych sesji

Najpierw załaduj skill `relay-contract` — układ katalogu, statusy, stopka, kotwice i szablony są tam.

Dla zmian, które nie mieszczą się w jednym kontekście agenta. Jeśli repozytorium ma własny, pełny proces dla nowych funkcji (specyfikacja → zadania → implementacja), użyj go; ten łańcuch jest dla zmian, które takiego procesu nie potrzebują. Ten skill nie zmienia kodu produkcyjnego.

## Procedura

1. **Sprawdź, co już jest.** `ls docs/plans/`. Plan o tym obszarze istnieje → rozszerz go albo podlinkuj jako poprzedni (przeczytaj jego „Podsumowanie” i „Poza zakresem”). Istniejący plan bez handoffów → uzupełnij brakujące sekcje (w tym `Bazowy SHA` z punktu 2) i przejdź do punktu 7, bez ponownej pełnej analizy.

2. **Ustal stan repozytorium.** Gałąź, `git rev-parse --short HEAD` (to będzie `Bazowy SHA`), `git status --short`. Niezacommitowane zmiany → zapytaj, czy plan ma je obejmować. Przeczytaj konwencje repozytorium.

3. **Zrozum cel.** Wypisz: co ma się zmienić, co ma zostać bez zmian (zachowanie, kontrakty publiczne, format danych, kompatybilność, konfiguracja…), jakie są ograniczenia. Cele formułuj tak, żeby dało się je sprawdzić.

4. **Przeanalizuj kod — sam, nie zgaduj.**
   - pliki objęte zmianą i ścieżki wywołań (LSP: `findReferences`, `incomingCalls`; bez LSP — wyszukiwanie tekstowe),
   - testy, konfiguracja, rejestracje zależności, skrypty buildu,
   - miejsca odwołujące się po nazwie lub tekście (refleksja, serializacja, klucze konfiguracji, szablony, skrypty),
   - historia kluczowych plików (`git log --oneline -- <plik>`).

   Szukaj realnych kosztów i ryzyk, rozbieżności (dwa miejsca opisujące to samo inaczej) i ukrytych zależności. Każde twierdzenie w planie ma kotwicę albo oznaczenie „do potwierdzenia w kroku N”.

5. **Bramka: pytania.** Pytania, od których zależy zakres albo krok 1, zadaj teraz (numerowane, z rekomendacją) i poczekaj na odpowiedź. Pozostałe wpisz do „Otwarte pytania” z założeniem obowiązującym do czasu odpowiedzi.

6. **Utwórz katalog i napisz plan.** `mkdir -p docs/plans/<slug>/artifacts docs/plans/<slug>/review`, potem `docs/plans/<slug>/<slug>.md` wg `references/plan-template.md` (w `relay-contract`):
   - diagnoza przed rozwiązaniem — „Jak to działa teraz”, „Problemy” z konkretami,
   - każda istotna alternatywa → wpis w „Decyzje” z jednym zdaniem uzasadnienia i odrzuconą opcją,
   - „Weryfikacja” — jak sprawdzimy każdy cel; wartości z pomiaru (z warunkami) albo z pokazanego wyliczenia; brak wartości wyjściowej → pierwszy krok ją ustala,
   - „Co musi zostać zachowane” z metodą sprawdzenia,
   - „Środowisko i pułapki” — komendy buildu i testów, znane pułapki z obejściami,
   - „Kolejność prac” — najpierw kroki usuwające niepewność (rozpoznanie, stan wyjściowy), potem w kolejności rosnącego ryzyka; każdy krok mieści się w jednej sesji, sam się buduje i przechodzi testy; ostatni wpis to „Review i podsumowanie”,
   - „Poza zakresem” — co świadomie pomijamy i dlaczego.

   Artefakty z analizy (np. wyniki wyjściowe) zapisuj w `artifacts/` bez sufiksu.

7. **Napisz handoffy** w katalogu planu wg `references/handoff-template.md`:
   - `<slug>.STEP1.md` — kompletny, `Handoff: gotowy`, ze „Stanem repozytorium”,
   - `<slug>.STEP2..N.md` — szkice (`Handoff: szkic`) z tym, co wiesz teraz: cel, zakres, poza zakresem, pliki i symbole, weryfikacja. Zapisz tu wiedzę z analizy — kolejne sesje jej nie będą miały,
   - w każdym stopka 1:1 z kontraktu.

8. **Nie zmieniaj kodu produkcyjnego.** Eksperyment potrzebny do analizy — tylko lokalnie; przed końcem odwróć go i sprawdź, że `git status` wygląda jak na początku (poza `docs/plans/<slug>/`).

9. **Sprawdź.** Test samowystarczalności dla STEP1, działające linki względne, „Kontrola spójności” z kontraktu.

10. **Zakończ streszczeniem dla użytkownika:** główne ustalenia, kolejność kroków, decyzje, otwarte pytania wymagające jego decyzji i polecenia startu do wyboru:
    - krok po kroku: `Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP1.md`
    - całość z jednej sesji: `/relay-run docs/plans/<slug>/<slug>.md`
