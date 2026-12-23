# Gałąź i commit

- Commit tylko na prośbę użytkownika, w formacie repozytorium. Ręcznie: na koniec planowania, kroku i review zaproponuj komunikat i zapytaj; następna sesja rusza w innym klonie albo w chmurze → przypomnij, że potrzebny jest też push. W `relay-run`: wg polityki ustalonej na starcie, commituje orkiestrator.
- Commity kroków nie trafiają na gałąź docelową bez wyraźnej zgody. Bieżąca gałąź jest docelowa → zaproponuj nową: `relay/<slug>` albo nazwę wg konwencji repozytorium; po utworzeniu zaktualizuj `Gałąź robocza` w planie.
- Lista do commita: `Pliki kroku:` tego kroku i wcześniejszych jeszcze niezacommitowanych — tylko te, które pokazuje `git status --short -uall`; sprawdź to jeszcze raz po `git reset` i skreśl ścieżki, których już nie pokazuje. Zawsze ze ścieżkami, bo w indeksie mogą być pliki użytkownika, a bez `reset` usunięcie lub przeniesienie będące już w indeksie przerywa `git add`:

  ```bash
  git reset -q -- <lista> docs/plans/<slug>
  git add -A -- <lista> docs/plans/<slug>
  git commit -m "<komunikat>" -- <lista> docs/plans/<slug>
  ```

- Sekrety, duże lub binarne pliki, wyniki buildu → nie dodawaj, zapytaj; plik z katalogu planu wyklucz też w commicie: `':!<plik>'` (w `artifacts/` zamiast dużego pliku zostaw ścieżkę i opis).
