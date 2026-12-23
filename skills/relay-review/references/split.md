# Podział dużego diffu na części

Recenzentów uruchamiasz kilku naraz; każdy dostaje w promptcie swoją linię `Część:`. Raport scenariuszy dostaje tylko część `A`.

- `A: cele i granice` — cele, warunki, zakres, zmiany tymczasowe, noty wykonawców; jako jedyna uruchamia build i testy.
- `B`, `C`… — po jednym agencie na obszar (moduł, warstwa), każdy poniżej progu z punktu 2: pełny diff swoich ścieżek, bez buildu i testów.
- Obszary są rozłączne i razem pokrywają wszystkie pliki od `SHA od`, także nieśledzone. Sprawdź to: zestaw plików (kontrakt) policzony osobno dla ścieżek każdego obszaru (`':/<ścieżka>'` zamiast `:/`), złożony razem, ma dać cały zestaw bez powtórzeń. Najłatwiej umykają pliki usunięte i przeniesione między obszarami.
- Uruchom wszystkie części równolegle.

## Zestawienie

Raport części zapisz bez zmian zaraz po jej powrocie do `review/review_r{K}_A.md`, `_B.md`…, a w `review/review_r{K}.md` zestawienie:

```markdown
# Review: <slug> — runda <K> (zestawienie)

Werdykt: <najgorszy z części>
Zakres: `git diff <SHA od>` — <liczba> plików bez katalogu planów; HEAD: `<sha z części>`

| Część | Zakres | Werdykt |
|---|---|---|
| [A](review_r<K>_A.md) | cele i granice | <…> |
| [B](review_r<K>_B.md) | <ścieżki> | <…> |

## Znaleziska

<jedna tabela: wiersze ze wszystkich części przepisane bez zmian>

## Niezweryfikowane

<pozycje ze wszystkich części przepisane bez zmian; część, która nie wróciła>
```
