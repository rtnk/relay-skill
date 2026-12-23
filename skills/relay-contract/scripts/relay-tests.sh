#!/usr/bin/env bash
# Build, testy i linter z zapisem wyniku razem z odciskiem drzewa. Gdy kod od ostatniego
# uruchomienia komendy się nie zmienił, podaje zapisany wynik zamiast uruchamiać ją drugi raz.
# Użycie: bash relay-tests.sh [--force] docs/plans/<slug> '<komenda>' ['<komenda>' …]
#   --force  uruchom mimo zapisanego wyniku
# Komendy działają w katalogu głównym repozytorium. Pełne logi: artifacts/tests/ w katalogu planu
# (poza commitem), na wyjściu tylko końcówka.
# Kod: 0 — wszystkie komendy zakończone kodem 0; 1 — któraś nie; 2 — błędne wywołanie.
# Zgodność: bash 3.2, narzędzia BSD i GNU.

usage() { printf 'BŁĄD: %s\nUżycie: relay-tests.sh [--force] docs/plans/<slug> '"'<komenda>'"' …\n' "$*" >&2; exit 2; }

force=''
[ "${1:-}" != --force ] || { force=1; shift; }
[ $# -ge 1 ] && [ -d "$1" ] || usage "podaj istniejący katalog planu (otrzymano: ${1:-nic})"
[ $# -ge 2 ] || usage "podaj co najmniej jedną komendę"

scripts=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
dir=$(CDPATH='' cd -- "$1" && pwd -P)
shift
root=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null) || usage "katalog planu nie leży w repozytorium git"
cd -- "$root" || exit 2

store=$dir/artifacts/tests
mkdir -p "$store" && printf '*\n' > "$store/.gitignore" || usage "nie można zapisywać w $store"

fingerprint() { bash "$scripts/relay-tree.sh" "$dir"; }

# Ostatnie $2 linii logu $1, bez kolorów i pustych linii.
show_tail() {
  sed $'s/\x1b\\[[0-9;?]*[a-zA-Z]//g; s/\r$//' "$1" | grep -v '^[[:space:]]*$' | tail -n "$2" | cut -c1-300 | sed 's/^/  | /'
}

tree=$(fingerprint) || tree=''
[ -n "$tree" ] || printf 'UWAGA: brak pełnego odcisku drzewa — wyniki nie będą użyte ponownie\n'
failed=0
total=0
for cmd in "$@"; do
  total=$((total + 1))
  key=$(printf '%s' "$cmd" | git hash-object --stdin | cut -c1-12)
  result=$store/$key.result
  log=$store/$key.log
  printf '== %s\n' "$cmd"

  # Zapis: odcisk, kod wyjścia, data, czas w sekundach, komenda — po jednym w linii.
  if [ -z "$force" ] && [ -n "$tree" ] && [ -f "$log" ] && [ "$(sed -n 1p "$result" 2>/dev/null)" = "$tree" ]; then
    code=$(sed -n 2p "$result")
    printf 'Wynik: kod %s — zapisany %s, kod źródłowy bez zmian\n' "$code" "$(sed -n 3p "$result")"
  else
    started=$(date +%s)
    ( bash -c "$cmd" ) > "$log.tmp" 2>&1 < /dev/null
    code=$?
    seconds=$(($(date +%s) - started))
    now=$(date '+%Y-%m-%d %H:%M')
    rm -f "$result"
    mv "$log.tmp" "$log"
    printf '%s\n%s\n%s\n%s\n%s\n' "$tree" "$code" "$now" "$seconds" "$cmd" > "$result"
    printf 'Wynik: kod %s — uruchomiono %s, %s s\n' "$code" "$now" "$seconds"
    after=$(fingerprint) || after=''
    if [ -n "$tree" ] && [ -n "$after" ] && [ "$after" != "$tree" ]; then
      printf 'UWAGA: komenda zmieniła pliki: %s\n' \
        "$(git -c core.quotePath=false diff --name-only "$tree" "$after" | awk 'NR <= 5 { printf "%s%s", (NR > 1 ? ", " : ""), $0 } END { if (NR > 5) printf " i %d innych", NR - 5 }')"
    fi
    tree=$after
  fi
  printf 'Log: %s (linii: %s)\n' "${log#"$root"/}" "$(wc -l < "$log" | tr -d ' ')"
  if [ "$code" = 0 ]; then
    show_tail "$log" 5
  else
    failed=$((failed + 1))
    show_tail "$log" 40
  fi
done
printf 'Podsumowanie: komend %d, z kodem różnym od 0: %d\n' "$total" "$failed"
[ "$failed" -eq 0 ]
