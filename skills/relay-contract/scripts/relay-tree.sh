#!/usr/bin/env bash
# Odcisk drzewa: skrót treści wszystkich plików repozytorium poza katalogiem planów, także
# niezacommitowanych i nieśledzonych (bez ignorowanych). Commit tych samych treści go nie zmienia,
# a indeks użytkownika zostaje nietknięty. Działa z każdego katalogu.
# Użycie: bash relay-tree.sh docs/plans/<slug>
# Wynik: jedna linia z odciskiem. Kod 2 — nie da się go policzyć; 3 — odcisk jest niepełny, bo git
# z podmodułu zapisuje tylko commit, a w nim są niezacommitowane zmiany.
# Zgodność: bash 3.2, narzędzia BSD i GNU.

fail() { printf 'BŁĄD: %s\n' "$*" >&2; exit 2; }

[ $# -eq 1 ] && [ -d "$1" ] || fail "podaj istniejący katalog planu, np. docs/plans/<slug> (otrzymano: ${*:-nic})"
dir=$(CDPATH='' cd -- "$1" && pwd -P) || fail "brak dostępu do $1"
root=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null) || fail "$1 nie leży w repozytorium git"
cd -- "$root" || fail "brak dostępu do $root"

# Wykluczany jest katalog z planami; plan leżący wprost w katalogu głównym — tylko on sam.
plans=$(dirname "$dir")
[ "$plans" != "$root" ] || plans=$dir
plans=${plans#"$root"/}

index=$(git rev-parse --git-path index)
tmp=$(mktemp -d) || fail "nie można utworzyć katalogu tymczasowego"
trap 'rm -rf "$tmp"' EXIT
[ ! -f "$index" ] || cp -p "$index" "$tmp/index" || fail "nie można skopiować indeksu"

export GIT_INDEX_FILE=$tmp/index
{ git rm -rfq --cached --ignore-unmatch -- ":(literal)$plans" &&
  git add -A -- . ":(exclude,literal)$plans"; } > "$tmp/log" 2>&1 || {
  cat "$tmp/log" >&2
  fail "git nie policzył odcisku"
}
git write-tree || fail "git nie zapisał drzewa"

# Porcelain v2, podmoduł: S<nowy commit><zmienione pliki><nieśledzone pliki>.
dirty=$(git -c core.quotePath=false status --porcelain=v2 --ignore-submodules=none -- . ":(exclude,literal)$plans" |
  sed -nE 's/^1 .. S.(M.|.U) ([^ ]+ ){5}//p; s/^2 .. S.(M.|.U) ([^ ]+ ){6}//p')
[ -z "$dirty" ] || {
  printf 'UWAGA: odcisk nie obejmuje niezacommitowanych zmian w podmodułach: %s\n' "$(printf '%s' "$dirty" | tr '\n' ' ')" >&2
  exit 3
}
