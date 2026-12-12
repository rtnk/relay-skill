# relay

Sztafeta świeżych agentów Claude Code dla zmian, które nie mieszczą się w jednej sesji. Plan wyznacza trasę, każda świeża sesja realizuje jeden krok, handoff przekazuje pałeczkę, a niezależny review zamyka plan.

## Skład

| Element | Rola |
|---|---|
| `relay-contract` | wspólny kontrakt: układ plików, statusy, stopka handoffu, kotwice do kodu, szablony |
| `relay-plan` | analiza kodu, plan, handoffy (STEP1 gotowy, kolejne jako szkice) |
| `relay-step` | realizacja jednego kroku w świeżej sesji, aktualizacja planu, przekazanie dalej |
| `relay-review` | zleca review subagentowi, zapisuje raport, pisze podsumowanie (sesja główna) |
| `relay-run` | orkiestrator: prowadzi kroki i review z jednej sesji, wraca do Ciebie tylko z pytaniami |
| agent `relay-runner` | realizuje jeden krok w subagencie; zamiast pytać zwraca pytania orkiestratorowi |
| agent `relay-reviewer` | niezależny recenzent: najpierw plan i diff, potem noty wykonawców; bez zmian w plikach |

## Instalacja

Skopiuj `skills/` i `agents/` do `.claude/` w repozytorium projektu albo do `~/.claude/`, żeby działały we wszystkich projektach:

```bash
git clone https://github.com/rtnk/relay-skill /tmp/relay-skill
mkdir -p .claude/skills .claude/agents
cp -R /tmp/relay-skill/skills/. .claude/skills/
cp /tmp/relay-skill/agents/*.md .claude/agents/
```

## Użycie

**Plan:** `/relay-plan <opis zmiany>` albo „przygotuj plan z handoffami: …”. Powstaje katalog `docs/plans/<slug>/` z planem i handoffami.

**Wariant A — z jednej sesji:** `/relay-run docs/plans/<slug>/<slug>.md`. Orkiestrator pyta na starcie o zakres, commity i pauzy, potem każdy krok zleca subagentowi `relay-runner`, robi review i wraca do Ciebie tylko z pytaniami o decyzje i blokadami. Przebieg zapisuje w `artifacts/run.md`; przerwany da się wznowić tym samym poleceniem.

**Wariant B — krok po kroku:**

1. W nowej sesji `/relay-step docs/plans/<slug>/<slug>.STEP1.md`. Każdy krok kończy się poleceniem startu następnego.
2. Po ostatnim kroku `/relay-review docs/plans/<slug>/<slug>.md`. Znaleziska mogą dodać kroki poprawek i kolejną rundę review.

## Pliki planu

```
docs/plans/<slug>/
├── <slug>.md            plan
├── <slug>.STEP1.md      handoffy kroków
├── <slug>.STEP2.md
├── artifacts/           logi, wyniki pomiarów, zrzuty, raporty narzędzi
│   └── run.md           dziennik orkiestratora (wariant A)
└── review/              raporty review: review_r1.md, review_r2.md…
```

## Zasady w skrócie

- Każdy krok to jedna świeża sesja; sam się buduje i przechodzi testy.
- Wiedza jest w jednym miejscu — w planie (decyzje, weryfikacja, pułapki środowiska, zmiany tymczasowe). Handoff niesie stan po poprzednim kroku oraz konkretne pliki i symbole.
- Zmiana zachowania, kontraktu publicznego albo istniejących testów — tylko po decyzji użytkownika.
- Weryfikacja uruchomieniem, nie deklaracją; wyniki, także porażki, trafiają do „Przebiegu” kroku.
- Review ocenia diff od bazowego SHA niezależnie od narracji wykonawców.
- Commit tylko na prośbę użytkownika; w wariancie A politykę commitów wybierasz na starcie.
- Orkiestrator nie czyta i nie zmienia kodu — pilnuje statusów, zadaje pytania i sprawdza wynik każdego kroku (spójność plików, build i testy).

## Wymagania

Claude Code ze skillami i subagentami oraz git. Orkiestrator i review działają w sesji głównej — subagent nie może uruchomić kolejnego subagenta.
