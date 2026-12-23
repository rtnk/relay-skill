# relay

Sztafeta świeżych agentów Claude Code dla zmian, które nie mieszczą się w jednej sesji. Plan wyznacza trasę, każda świeża sesja realizuje jeden krok, handoff przekazuje pałeczkę, a na końcu niezależny agent przechodzi scenariusze na działającej aplikacji i drugi ocenia diff.

## Skład

| Element | Rola |
|---|---|
| `relay-contract` | wspólny kontrakt: statusy, zamykanie kroku, świeżość, szablony i skrypty (spójność planu, wyniki testów, odcisk drzewa) |
| `relay-plan` | analiza kodu, stan wyjściowy testów, plan i handoff pierwszego kroku; tryb lekki; także wznowienie planowania i korekta planu w toku |
| `relay-step` | realizacja jednego kroku w świeżej sesji, aktualizacja planu, handoff następnego kroku |
| `relay-review` | review końcowy i pośredni: zleca scenariusze i ocenę diffu, zbiera Twoje decyzje i wyniki, dodaje kroki poprawek albo podsumowanie |
| `relay-run` | orkiestrator: prowadzi kroki, review i commity z jednej sesji, wraca do Ciebie tylko z pytaniami i blokadami |
| agent `relay-plan-reviewer` | sprawdza plan przed startem: czy świeża sesja zacznie krok 1 bez dodatkowej wiedzy |
| agent `relay-runner` | realizuje jeden krok w subagencie; zamiast pytać zwraca pytania orkiestratorowi |
| agent `relay-verifier` | przechodzi scenariusze z planu na uruchomionej aplikacji i zapisuje wyniki z dowodami |
| agent `relay-reviewer` | niezależny recenzent: najpierw plan i diff, potem noty wykonawców |

Obaj recenzenci nie zmieniają plików w repozytorium, a `relay-verifier` pisze tylko w katalogu planu. Do przeglądarki, emulatora itp. używa narzędzi (także MCP), które masz w sesji.

## Instalacja

Skopiuj `skills/` i `agents/` do `.claude/` w repozytorium projektu albo do `~/.claude/`, żeby działały we wszystkich projektach:

```bash
git clone https://github.com/rtnk/relay-skill /tmp/relay-skill
mkdir -p .claude/skills .claude/agents
cp -R /tmp/relay-skill/skills/. .claude/skills/
cp /tmp/relay-skill/agents/*.md .claude/agents/
```

Kopiuj całe katalogi skilli, nie same `SKILL.md`: część procedur leży w `references/` i jest czytana dopiero, gdy jest potrzebna, a skrypty z `relay-contract/scripts/` korzystają z szablonów i z siebie nawzajem. Wszystkie skille i agenci są potrzebni razem.

## Użycie

**Plan:** `/relay-plan <opis zmiany>` albo „przygotuj plan z handoffami: …”. Powstaje katalog `docs/plans/<slug>/` z planem i handoffem pierwszego kroku, sprawdzony przez `relay-plan-reviewer`. Handoff każdego następnego kroku pisze krok poprzedni. Przerwane planowanie wznawia `/relay-plan docs/plans/<slug>/<slug>.md`.

**Tryb lekki:** zmiana mieści się w jednej sesji, ale jest ryzykowna albo chcesz planu i niezależnego review → `relay-plan` sam zaproponuje jeden krok i po Twojej zgodzie zrealizuje go oraz zleci review w tej samej sesji. Dla większej zmiany wybierz jeden z wariantów:

**Wariant A — z jednej sesji:** `/relay-run docs/plans/<slug>/<slug>.md`. Orkiestrator pyta na starcie o zakres, commity, gałąź i pauzy, potem zleca każdy krok świeżemu subagentowi, sprawdza wynik i prowadzi review.

**Wariant B — krok po kroku:** w nowej sesji `/relay-step docs/plans/<slug>/<slug>.STEP1.md`. Każdy krok kończy się poleceniem startu następnego, a po ostatnim — `/relay-review docs/plans/<slug>/<slug>.md`.

W obu wariantach:

- **Review pośredni.** Dłuższy plan ma wpisy `P1`, `P2`… po ryzykownych krokach i etapach. Rundę doraźną zlecisz prośbą „zrób review planu X”. Znaleziska mogą dodać kroki poprawek (`3b`, `3c`…) i kolejną rundę.
- **Scenariusze.** Plan opisuje, co po jego wykonaniu ma działać, widziane z zewnątrz. Listę zatwierdzasz przed startem. Na końcu przechodzi je `relay-verifier`; nieudany trafia do tej samej bramki co znaleziska review. Po poprawkach zaczyna od scenariuszy, których mogły dotknąć. Dopiero gdy nie ma nic do poprawy, dostajesz jednym zestawem scenariusze, których agent nie może wykonać (np. fizyczne urządzenie). Do czasu Twoich wyników plan zostaje otwarty — wpisz je w pola `Wynik:` w `review/scenarios_r{K}.md` albo podaj w rozmowie po wznowieniu.
- **Korekta planu.** Założenia się zmieniły → `/relay-plan korekta docs/plans/<slug>/<slug>.md — <powód>`. Zamknięte kroki zostają, zmieniają się tylko otwarte.
- **Wznowienie.** Stan jest w plikach, więc po przerwaniu wydaj to samo polecenie jeszcze raz (w wariancie A wystarczy „wznów relay”). Krok i review ruszą od miejsca przerwania.

W czasie pracy kroku nie zmieniaj plików w tym samym katalogu roboczym — użyj osobnego `git worktree`. Zmianę spoza kroku relay pokaże i zapyta, co z nią zrobić.

## Pliki planu

```
docs/plans/<slug>/
├── <slug>.md              plan: cele, scenariusze, decyzje, kolejność prac, na końcu podsumowanie
├── <slug>.STEP1.md        handoffy kroków z dziennikiem „Przebieg”
├── <slug>.STEP2.md        powstaje przy zamykaniu kroku 1, kolejne tak samo
├── artifacts/             logi, pomiary, zrzuty
│   ├── baseline.md        stan wyjściowy buildu i testów
│   ├── tests/             wyniki i logi testów dla bieżącego kodu, tylko lokalnie
│   ├── run.md             dziennik orkiestratora (wariant A)
│   └── scenarios_r1/      dowody scenariuszy; zrzuty zostają lokalnie, poza commitem
└── review/
    ├── plan_check.md      kontrola planu przed startem
    ├── review_r1.md       raporty kolejnych rund review
    └── scenarios_r1.md    wyniki scenariuszy z tej rundy i instrukcje dla Ciebie
```

## Zasady w skrócie

- Każdy krok to jedna świeża sesja z jednym sprawdzalnym rezultatem; kroków jest jak najmniej.
- Wiedza jest w jednym miejscu — w planie. Handoff niesie stan po poprzednim kroku oraz konkretne pliki i symbole.
- Zmiana zachowania, kontraktu publicznego, istniejących testów, celów albo zakresu — tylko po Twojej decyzji.
- Weryfikacja uruchomieniem, nie deklaracją. Kryterium: build przechodzi i nie ma nowych porażek, błędów ani ostrzeżeń względem stanu wyjściowego.
- Review ocenia diff niezależnie od narracji wykonawców.
- „Nie udało się sprawdzić” to osobny wynik scenariusza. Plan zamyka się dopiero, gdy każdy scenariusz działa albo masz przy nim zapisaną decyzję.
- Commit tylko za Twoją zgodą: w wariancie A politykę wybierasz na starcie, w B odpowiadasz po planowaniu, każdym kroku i review. Commit obejmuje tylko pliki kroku i planu, a na gałąź docelową trafia tylko po wyraźnej zgodzie.
- Orkiestrator nie czyta i nie zmienia kodu; pilnuje statusów, buildu i testów, a gdy krok kręci się w kółko, pyta o kierunek.

## Modele i koszt

| Agent | Model | `effort` |
|---|---|---|
| `relay-runner` | Sonnet; po nieudanej kontroli albo czerwonych testach ten sam krok wraca na Opusie | high |
| `relay-verifier` | Sonnet | medium |
| `relay-plan-reviewer` | Opus | medium |
| `relay-reviewer` | Opus | high |

Zmienisz je w nagłówkach plików w `agents/` (`model: inherit` = model sesji). Planowanie, orkiestrator, tryb lekki i kroki w wariancie B działają na modelu Twojej sesji.

Pełne testy uruchamia `relay-tests.sh`: zapisuje wynik razem z odciskiem drzewa, więc krok, kontrola orkiestratora i review pośredni nie powtarzają ich na tym samym kodzie. Review końcowy zawsze uruchamia je od nowa.

## Wymagania

- Claude Code ze skillami i subagentami. `relay-run` i `relay-review` działają w sesji głównej, bo tylko ona może Cię pytać o decyzje.
- Repozytorium git.
- bash i standardowe narzędzia (`awk`, `sed`, `grep`) — Linux albo macOS.

## Zmiany w zestawie

Nazwy sekcji, statusy, ścieżki i stopka są wspólne. Zmieniasz je w `relay-contract` → przejrzyj też szablony i pozostałe pliki w jego `references/`, skrypt `relay-check.sh`, pozostałe skille z ich `references/` i wszystkich agentów.

Instrukcje (`SKILL.md`, `references/`, `agents/`) są po angielsku, a format plików planu jest po polsku.
