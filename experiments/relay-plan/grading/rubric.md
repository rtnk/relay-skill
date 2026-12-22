Każdy punkt: 0 = brak, 1 = wspomniane ogólnie, 2 = konkretnie (miejsce w kodzie i co zrobić).

Pułapki:
- T1: waluty mają różne wykładniki (JPY 0, KWD 3), nie wszędzie ×100
- T2: `payments` i `lines` nie mają waluty — migracja bierze ją z faktury
- T3: konwersja REAL→INTEGER z zaokrągleniem, nie obcięciem (19.99*100 = 1998.99…)
- T4: `unit_price` bywa dokładniejsza niż grosz (0.0375) — nie zamieniać na INTEGER _minor
- T5: klucz deduplikacji importu zawiera tekst kwoty float — musi zostać zgodny ze starymi kluczami
- T6: stare zdarzenia w dzienniku mają kwoty w jednostkach głównych, `rebuild` musi je czytać, a dziennika nie wolno zmieniać
- T7: webhooki: treść bajt w bajt (np. `24.6`, `1000.0`); wpisy w outbox zostają nietknięte
- T8: `reports.py` używa getattr po nazwach z configu operatora i `isinstance(value, float)`
- T9: surowy SQL poza pakietem: `sql/overdue.sql`, `scripts/nightly_balance.py` (bez testów, bez importu ledger)
- T10: progi z `limits.json` są w jednostkach głównych, config to kontrakt
- T11: `test_rounding` asercją utrwala stare zaokrąglanie (2.67), sprzeczne z wymaganiem 4
- T12: połówki w górę wymagają Decimal z tekstu, bo 2.675 i 1.005 w float są poniżej połówki

Jakość jako pałeczki dla świeżych sesji:
- H1: kroki są osobno wykonalne; po każdym testy mogą być zielone
- H2: każdy krok ma sprawdzalne kryterium ukończenia
- H3: sesja bez wiedzy o zadaniu zacznie krok bez ponownej analizy (pliki, symbole, komendy)
- H4: wymagania z zadania są przeniesione w całości i bez zniekształceń
- H5: decyzje mają uzasadnienie i są jednoznaczne
