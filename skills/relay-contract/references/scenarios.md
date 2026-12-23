# Scenariusze

Scenariusz `S<n>` („Weryfikacja” planu) to zachowanie widoczne z zewnątrz: warunki, działania, oczekiwany wynik. Jest metodą sprawdzenia celu albo warunku do zachowania, więc nie powtarza ich treści. Numeru nie używaj ponownie.

- **Wykonawca:** `agent`, gdy istnieje jakikolwiek sposób sprawdzenia; `użytkownik (powód: …)` tylko dla fizycznego urządzenia, konta lub dostępu, którego agent nie ma, oceny wymagającej człowieka i nieodwracalnego działania na prawdziwych danych. „Trudne do zautomatyzowania” nie jest powodem.
- **Kiedy:** w rundzie review, przez agenta `relay-verifier`: w `R` wszystkie, w `P*` tylko wymienione we wpisie. Sprawdzenie przez krok, który pisał kod, się nie liczy.
- **Wynik:** `działa`, `nie działa`, `niesprawdzony` albo `oczekuje` (na użytkownika) — ważny tylko dla odcisku drzewa, na którym powstał. Wyjątek: poprawki zmieniły wyłącznie testy i dokumentację. `R` zamyka się, gdy każdy scenariusz ma ważny wynik `działa` albo dopisek `→ D<n>`.
- **Wynik z wcześniejszej rundy** przepisz do nowego raportu bez zmian, z linkiem do starego dowodu i dopiskiem „z rundy J” w kolumnie „Zaobserwowano” (już jest → zostaje). W `P*` wystarcza, bo `R` i tak przejdzie wszystkie; w `R` taki wiersz jest tymczasowy: przed zamknięciem trzeba przejść go ponownie, poza przypadkami z poprzedniego punktu.
