# Wznowienie review

Numery punktów odnoszą się do `relay-review`.

Wpis review ma `[~]`; `K` bierz z jego ostatniej noty. Bieżąca gałąź inna niż `Gałąź robocza` → zapytaj. Potem:

- **Nie ma `review/review_r{K}.md`** → raport scenariuszy ma `Sprzątanie: w toku` → najpierw zleć `relay-verifier` z `Scenariusze: brak` i `Użytkownika: brak`: tylko ten raport mówi, co zostało po przerwanej sesji, a pozostałości mogą zmieniać odcisk. Potem porównaj odcisk drzewa z notą. Kod albo baza się zmieniły → usuń pliki tej rundy i powtórz ją z tym samym `K` od punktu 2. Bez zmian → zleć tylko to, czego brakuje: scenariusze bez wiersza w `scenarios_r{K}.md` (w kolejnej rundzie z podziałem wg `references/fix-round.md`), potem review, a przy podziale części bez pliku `review_r{K}_*.md` i zestawienie.
- **Raport jest, a nota ma `trwa` albo `decyzje: oczekują`** → uzupełnij notę i przejdź od razu do bramki (punkt 5). Kod się zmienił → powiedz o tym już w bramce i zaproponuj kolejną rundę.
- **Nota ma `scenariusze użytkownika: oczekują`** → punkt 7: odczytaj pola `Wynik:` z raportu, niewypełnione pokaż jeszcze raz.
- **Decyzje są zapisane** → dokończ punkt 6 (brakujące handoffy i wpisy) albo 7.
