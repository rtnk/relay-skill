---
name: relay-step
description: Realizuje jeden krok sztafety relay (plik docs/plans/{slug}/{slug}.STEP{N}.md) w świeżej sesji; na koniec aktualizuje plan nadrzędny i uzupełnia handoff kolejnego kroku albo oznacza plan jako gotowy do review. Frazy - "zrealizuj STEP3", "zrealizuj krok N planu X", "kontynuuj plan X", "następny krok planu X", "kolejny krok relay", "relay-step", albo ścieżka docs/plans/*/*.STEP*.md.
---

# relay-step — realizacja jednego kroku

Najpierw załaduj skill `relay-contract` — układ katalogu, statusy, stopka, „Stan repozytorium”, kotwice.

Katalog planu to `docs/plans/<slug>/`; wszystkie ścieżki niżej są względem niego.

Uruchomiony przez orkiestrator `relay-run` (agent `relay-runner`, prompt mówi „tryb subagenta”) → stosuj sekcję „Tryb subagenta” na końcu; ma pierwszeństwo przed każdym „zapytaj” i przed punktem 8.

## 1. Ustal krok

- Podana ścieżka `<slug>.STEP{N}.md` → ten krok.
- Podany plan, katalog planu albo „kontynuuj plan X” → pierwszy wpis `[~]` w „Kolejność prac”, a jeśli go nie ma — pierwszy `[ ]`.
- Wypada „Review i podsumowanie” albo plan ma `Status planu: gotowy do review` → przekaż do skilla `relay-review`.
- Niejasne → jedno pytanie.

## 2. Przeczytaj

Handoff w całości. Z planu (`<slug>.md`): Cele, Decyzje, Kolejność prac, Poza zakresem, Środowisko i pułapki, Zmiany tymczasowe oraz sekcje wskazane w handoffie. Poprzednie handoffy tylko w razie potrzeby. Załaduj skille wskazane w handoffie.

## 3. Sprawdź gotowość i świeżość

- `Handoff: szkic` przy N > 1 → poprzedni krok nie został domknięty. Zatrzymaj się i zapytaj.
- Krok ma `[~]` i niepusty „Przebieg” → **wznowienie**: ustal z `git status` i `git diff`, co z „Przebiegu” faktycznie jest w kodzie, i kontynuuj od ostatniego wpisu.
- Porównaj „Stan repozytorium” z bieżącym (`git branch --show-current`, `git log --oneline <HEAD z handoffu>..`, `git status --short`) i odczytaj kotwice z „Pliki i symbole”. Rozjazd → opisz go i zapytaj, zanim zaczniesz.

## 4. Realizuj tylko zakres kroku

- Oznacz krok w planie: `[~] w toku <date +%F>`.
- Rzeczy z „Poza zakresem” — nie ruszać. Refaktoryzacje „przy okazji” — nie.
- Po każdej istotnej zmianie dopisz wpis do „Przebieg”: co, gdzie (kotwica), odchylenie od planu, problem i obejście. To pamięć kroku — przetrwa kompaktowanie kontekstu i przerwanie sesji.
- **Bramka:** zmiana zachowania, kontraktu publicznego albo istniejących testów (modyfikacja lub usunięcie asercji czy przypadków) → najpierw decyzja użytkownika i wpis w „Decyzje”. Dodanie nowych testów nie wymaga zgody.
- Kod dodany tylko na czas prac (diagnostyka, flagi, stuby) → wpis w „Zmiany tymczasowe” planu.
- **Krok za duży na jedną sesję:** zatrzymaj się w spójnym stanie (build i testy przechodzą), zawęź krok N w planie do zrobionej części, resztę wstaw jako krok `{N}b` z własnym handoffem `<slug>.STEP{N}b.md`.

## 5. Weryfikuj uruchomieniem, nie deklaracją

Build, testy i sprawdzenia z „Weryfikacja” handoffu — metodą z planu. Artefakty zapisuj w `artifacts/` z sufiksem `_step{N}`. Wyniki, także porażki, zapisz w „Przebieg”. Czego nie da się zweryfikować — napisz wprost dlaczego.

## 6. Zaktualizuj plan

- „Kolejność prac”: `[x]`, `Wykonany <date +%F>`, link do handoffu i nota: zmiany, odchylenia, skorygowane wartości, artefakty (`artifacts/*_step{N}.*`).
- „Decyzje”, „Środowisko i pułapki” (nowe dopisz, nieaktualne usuń), „Zmiany tymczasowe”.
- Krok zmienił założenia kolejnych kroków → popraw ich opisy w planie i ich szkice.

## 7. Przekaż dalej

- Następny jest krok realizacyjny → uzupełnij jego handoff: „Stan repozytorium”, „Stan po kroku N” (z „Przebiegu”), korekty celu, plików i weryfikacji; ustaw `Handoff: gotowy`; stopka 1:1. Nie ma szkicu → napisz handoff od zera wg szablonu.
- Następne jest „Review i podsumowanie” → ustaw `Status planu: gotowy do review`.
- Uruchom „Kontrolę spójności” z kontraktu.

## 8. Zakończ

Krótko dla użytkownika: co zrobiono, wyniki weryfikacji, odchylenia, sprawy do decyzji, propozycja komunikatu commita (format repozytorium) z pytaniem, czy commitować, oraz polecenie startu:
`Nowa sesja: /relay-step docs/plans/<slug>/<slug>.STEP{N+1}.md` albo `/relay-review docs/plans/<slug>/<slug>.md`.

Commit tylko na prośbę użytkownika.

## Tryb subagenta

Nie masz kontaktu z użytkownikiem. Orkiestrator przekaże mu twoje pytania, zapisze odpowiedzi w planie i uruchomi świeżą sesję tego samego kroku.

- **Każde „zapytaj”** (punkty 1, 3, 4) → dopisz w „Przebieg” wpis `PYTANIE Q<n>`: pytanie, kontekst, opcje ze skutkami, rekomendacja oraz stan pracy — co zrobione, co czeka na odpowiedź. Zatrzymaj się i zwróć „Wynik kroku” (kontrakt) ze statusem `PYTANIE`. Nie wybieraj opcji za użytkownika i nie zgaduj odpowiedzi.
- **Wznowienie po odpowiedzi:** orkiestrator zapisał ją w „Decyzje” i w „Przebieg” — przeczytaj obie i kontynuuj jak przy wznowieniu z punktu 3.
- **Potrzebny człowiek** (weryfikacja ręczna, urządzenie, dostęp, rozjazd stanu repozytorium) → wpis w „Przebieg” i status `BLOKADA` z opisem, co ma zrobić użytkownik i jaki wynik podać.
- **Punkt 1:** wypada review → status `REVIEW`, nie ładuj `relay-review`.
- **Punkt 4, krok za duży** → po zawężeniu i handoffie `{N}b` status `CZĘŚCIOWY`.
- **Punkt 8** zastępuje „Wynik kroku” ze statusem `WYKONANY` (po punktach 5–7): bez pytania o commit i bez polecenia startu. Nie commituj — komunikat podaj w polu `Commit`.
- Nie uruchamiaj subagentów i nie zaczynaj następnego kroku.
