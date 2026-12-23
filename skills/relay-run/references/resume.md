# Przerwanie i wznowienie

Stan jest w plikach: statusy w planie, „Przebieg” kroków, `run.md`. Ponowne `/relay-run` zaczyna od „Start — bramka”, z różnicami:

- Zamiast pytań o zakres, commity i pauzy pokaż ustawienia z `run.md` i zapytaj, czy obowiązują. `Stan przebiegu: zakończony` → o zakres zapytaj na nowo, bo poprzedni jest wykonany. O pliki z jego listy zaakceptowanych nie pytaj ponownie. Przy `Stan przebiegu: trwa` upewnij się też, że przebieg nie działa w innej sesji.
- Ostatni zamknięty krok nie ma wiersza w `run.md` albo ma pustą kolumnę „Commit” → przed pętlą dokończ jego kontrolę i commit.
- Krok `[~]` z ostatnim zwrotem `PYTANIE` albo `BLOKADA` bez rozstrzygnięcia, także po „przerwij” → wróć do tej bramki bez uruchamiania runnera; pytanie jest w „Przebieg” kroku. Inaczej wznów go z „wznowienie po przerwaniu”. Ostatni zwrot to `kontrola: …` albo `BLOKADA` z powodu testów → na mocniejszym modelu („Pętla”, krok 2).
- Wpis `P*` albo `R` ze statusem `[~]` → sekcja „Review” dokończy rundę.
