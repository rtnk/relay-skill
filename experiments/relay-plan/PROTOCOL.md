# Eksperyment: planowanie z `relay-plan` i bez

Protokół zapisany przed pierwszym uruchomieniem.

**Pytanie:** czy plan z `relay-plan` prowadzi do lepszego wyniku niż plan tego samego modelu bez skilla?

**Zadanie:** `TASK.md` na aplikacji `fixture/` — przejście kwot z float na jednostki mniejsze waluty.

## Ramiona
Ten sam prompt, model i repo. Prompt w obu prosi o plan na kroki dla świeżych sesji, zapisany w `docs/plans/`.
- **relay:** skille i agenci relay w `.claude/`, prompt zaczyna się od `/relay-plan`.
- **baseline:** bez skilli.

Pytania planisty dostają w obu ramionach tę samą odpowiedź: „przyjmij swoje rekomendacje”.

## Przebieg
1. 3 niezależne plany na ramię.
2. Każdy plan wykonywany 2 razy: łańcuch świeżych sesji słabszego modelu, po jednym kroku, z identycznym promptem, bez skilli i bez `TASK.md`. Wykonawca zna tylko repo i pliki planu. Słabszy model — żeby wynik zależał od planu.

## Ocena
1. **Główna:** odsetek z 25 ukrytych kontroli (`grading/grade.py`) po wykonaniu planu. Jednostką analizy jest plan (n=3 na ramię), nie wykonanie.
2. **Jakość planu:** dwie ślepe oceny każdego planu wg `grading/rubric.md`; ramię nieujawnione (format może je zdradzać).
3. **Koszt:** USD, czas, liczba sesji.

Wniosek „relay lepszy” tylko, gdy najsłabszy plan relay jest nie gorszy niż najlepszy baseline. Inaczej: brak rozstrzygnięcia przy tej próbie.

## Odchylenia od protokołu
- Pierwsza wersja `run.py` szukała `PLAN_ZAKONCZONY` w dowolnym miejscu odpowiedzi, więc zdanie „nie kończę linią PLAN_ZAKONCZONY” przerywało łańcuch za wcześnie. Błąd wykryto po obejrzeniu wyników. Te wyniki odrzucono, a przerwane łańcuchy wznowiono od miejsca zatrzymania w obu ramionach. Teraz znacznik musi być ostatnią linią.
