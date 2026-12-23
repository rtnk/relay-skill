#!/usr/bin/env bash
# Kontrola spójności plików planu relay. Tylko odczyt.
# Użycie: bash relay-check.sh docs/plans/<slug>
# Wynik: linie „BŁĄD: …” i „UWAGA: …” oraz podsumowanie; kod 1, gdy jest BŁĄD.
# Zgodność: bash 3.2, narzędzia BSD i GNU.

export LC_ALL=C

errors=0
warnings=0
err() { errors=$((errors + 1)); printf 'BŁĄD: %s\n' "$*"; }
warn() { warnings=$((warnings + 1)); printf 'UWAGA: %s\n' "$*"; }
finish() {
  printf 'Podsumowanie: %s — błędy: %d, uwagi: %d\n' "${slug:-?}" "$errors" "$warnings"
  [ "$errors" -eq 0 ]
  exit
}

# Treść bez komentarzy HTML; numery linii zostają, niedomknięty komentarz nie jest usuwany.
strip_comments() {
  tr -d '\r' < "$1" | awk '
    { text = text $0 "\n" }
    END {
      while ((start = index(text, "<!--")) > 0) {
        rest = substr(text, start + 4)
        len = index(rest, "-->")
        if (len == 0) break
        printf "%s", substr(text, 1, start - 1)
        inner = substr(rest, 1, len - 1)
        gsub(/[^\n]/, "", inner)
        printf "%s", inner
        text = substr(rest, len + 3)
      }
      printf "%s", text
    }'
}

# Usuwa bloki kodu ``` i ~~~ (zostawia puste linie).
strip_fences() {
  awk '
    /^[ \t]*(```|~~~)/ { fenced = !fenced; print ""; next }
    { print (fenced ? "" : $0) }'
}

# Wartość pola „Nazwa: wartość” z pierwszej pasującej linii (stdin).
field() {
  sed -n "s/^$1:[[:space:]]*//p" | sed -n '1s/[[:space:]]*$//p'
}

trim() { printf '%s' "$1" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//'; }

# Pola <…> z bloku ```markdown szablonu, po jednym w linii.
template_fields() {
  strip_comments "$1" | awk '
    /^```markdown/ { inside = 1; next }
    /^```/ { inside = 0 }
    inside {
      line = $0
      while (match(line, /<[^<>]*>/)) {
        token = substr(line, RSTART, RLENGTH)
        line = substr(line, RSTART + RLENGTH)
        if (token == "<slug>") { token = "<slug>." }
        if (!(token in seen)) { seen[token] = 1; print token }
      }
    }'
}

# Zgłasza pola szablonu $2 zostawione dosłownie w pliku $1.
check_fields() {
  local found
  found=$({ template_fields "$2"; echo '=== plik ==='; strip_comments "$1"; } | awk '
    !body && $0 == "=== plik ===" { body = 1; next }
    !body { token[++n] = $0; next }
    {
      nr++
      for (i = 1; i <= n; i++) if (index($0, token[i])) {
        count++
        if (count <= 5) list = list (count > 1 ? "; " : "") "l. " nr " " token[i]
        break
      }
    }
    END { if (count) print count " — " list (count > 5 ? "; …" : "") }')
  [ -z "$found" ] || err "$(basename "$1"): niewypełnione pola szablonu, linii: $found"
}

# Nagłówki „## …” z bloku ```markdown szablonu, po jednym w linii; z nagłówka z polem <…> sam początek.
template_sections() {
  strip_comments "$1" | awk '
    /^```markdown/ { inside = 1; next }
    /^```/ { inside = 0 }
    inside && /^## / { sub(/[ \t]*(<.*)?$/, ""); print }'
}

# Zgłasza sekcje szablonu $2, których w pliku $1 nie ma albo są puste. Treścią nie są komentarze, linie ---,
# podtytuły ani punkty bez tekstu; „(brak)” jest. „Przebieg” wypełnia dopiero sesja kroku, więc może być pusty.
check_sections() {
  local problem
  while IFS= read -r problem; do
    [ -z "$problem" ] || err "$(basename "$1"): $problem"
  done < <({ template_sections "$2"; echo '=== plik ==='; strip_comments "$1"; } | awk '
    !body && $0 == "=== plik ===" { body = 1; next }
    !body { want[++n] = $0; next }
    /^[ \t]*(```|~~~)/ { fenced = !fenced; next }
    !fenced && /^##? / {
      current = 0
      for (i = 1; i <= n; i++) {
        rest = substr($0, length(want[i]) + 1)
        if (index($0, want[i]) == 1 && rest !~ /^[A-Za-z0-9]/) { current = i; found[i] = 1; break }
      }
      next
    }
    current {
      line = $0
      if (!fenced) {
        if (line ~ /^#+ / || line ~ /^[ \t]*---+[ \t]*$/) next
        sub(/^[ \t]*([-*+]|[0-9]+[.)])([ \t]+|$)/, "", line)
        sub(/^\[[ xX]\]/, "", line)
      }
      if (line ~ /[^ \t]/) full[current] = 1
    }
    END {
      for (i = 1; i <= n; i++) {
        name = substr(want[i], 4)
        if (!found[i]) print "brak sekcji „" name "”"
        else if (!full[i] && name != "Przebieg") print "pusta sekcja „" name "” — uzupełnij albo wpisz „(brak)”"
      }
    }')
}

# Zgłasza względne linki do plików .md, których nie ma.
check_links() {
  local target path
  while IFS= read -r target; do
    path=${target%%#*}
    case $path in
      *://* | /* | '') continue ;;
      *.md) [ -e "$dir/$path" ] || err "$(basename "$1"): link do nieistniejącego pliku: $path" ;;
    esac
  done < <(strip_comments "$1" | strip_fences | sed 's/`[^`]*`//g' | awk '
    {
      line = $0
      while (match(line, /\]\([^)]*\)/)) {
        link = substr(line, RSTART + 2, RLENGTH - 3)
        line = substr(line, RSTART + RLENGTH)
        sub(/^[ \t]+/, "", link)
        sub(/[ \t]+["\047].*$/, "", link)
        gsub(/%20/, " ", link)
        print link
      }
    }' | sort -u)
}

# Stopka: od znacznika do końca pliku, bez końcowych pustych linii.
footer() {
  tr -d '\r' < "$1" | awk '
    /^<!-- relay-footer v[0-9]+/ { inside = 1 }
    inside && template && /^```/ { exit }
    inside && /^[ \t]*$/ { blank = blank "\n"; next }
    inside { printf "%s%s\n", blank, $0; blank = "" }' template="${2:-}" -
}

slug=$(basename "${1:-?}")
if [ $# -ne 1 ] || [ ! -d "$1" ]; then
  err "podaj istniejący katalog planu, np. docs/plans/<slug> (otrzymano: ${*:-nic})"
  finish
fi
dir=$(CDPATH='' cd -- "$1" && pwd)
slug=$(basename "$dir")
plan=$dir/$slug.md

refs=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../references" 2>/dev/null && pwd)
for f in plan-template.md handoff-template.md; do
  if [ ! -f "$refs/$f" ]; then
    err "brak szablonu references/$f obok skryptu — skopiuj cały katalog relay-contract"
    finish
  fi
done

if [ ! -f "$plan" ]; then
  err "brak planu $slug.md w $dir"
  finish
fi

# --- Plan ---

status=$(strip_comments "$plan" | field 'Status planu')
case $status in
  szkic | 'w toku' | 'gotowy do review' | 'w review' | 'zakończony') ;;
  '') err "$slug.md: brak linii „Status planu: …”" ;;
  *) err "$slug.md: niedozwolony status planu: $status" ;;
esac

mode=$(strip_comments "$plan" | field 'Tryb')
case $mode in
  '' | 'pełny' | 'lekki') ;;
  *) [ "$status" = szkic ] || err "$slug.md: niedozwolony tryb: $mode (dozwolone: pełny, lekki)" ;;
esac

[ "$status" = szkic ] || check_fields "$plan" "$refs/plan-template.md"
check_links "$plan"

# Wpisy z „Kolejność prac” w postaci „ID znak”, np. „3b x”; pusty znak zapisany jako „o”.
entries=$(strip_comments "$plan" | strip_fences | awk '
  /^## / { inside = ($0 ~ /^## Kolejność prac/) }
  inside && /^([0-9]+[a-z]?|P[0-9]+|R)\.[ \t]+\[[^]]*\]([^(]|$)/ {
    id = $0; sub(/\..*$/, "", id)
    mark = $0; sub(/^[^[]*\[/, "", mark); sub(/\].*$/, "", mark)
    print id, (mark == " " ? "o" : (mark == "o" || mark == "" ? "?" : mark))
  }')

in_progress=''
open_steps=''
first_open=''
closed=''
step_ids=' '
while read -r id mark; do
  [ -n "$id" ] || continue
  case $mark in
    o | '~' | x | -) ;;
    *) err "$slug.md: wpis $id ma niedozwolony status (dozwolone: [ ], [~], [x], [-])" ;;
  esac
  [ "$mark" != '~' ] || in_progress="$in_progress $id"
  case $id in P* | R) continue ;; esac
  step_ids="$step_ids$id "
  # Handoff pisze krok poprzedni, więc dalsze kroki [ ] nie mają jeszcze pliku.
  if [ ! -f "$dir/$slug.STEP$id.md" ]; then
    case $mark in
      -) ;;
      o)
        if [ -z "$first_open" ] && [ -n "$closed" ]; then
          warn "$slug.md: następny krok $id nie ma pliku $slug.STEP$id.md — pisze go sesja tego kroku"
        elif [ -z "$first_open" ]; then
          err "$slug.md: wpis $id nie ma pliku $slug.STEP$id.md"
        fi ;;
      *) err "$slug.md: wpis $id nie ma pliku $slug.STEP$id.md" ;;
    esac
  fi
  case $mark in
    x | -) closed=1 ;;
    *) open_steps="$open_steps $id"; [ -n "$first_open" ] || first_open=$id ;;
  esac
done <<< "$entries"

[ "$step_ids" != ' ' ] || [ "$status" = szkic ] ||
  err "$slug.md: brak wpisów realizacyjnych w „Kolejność prac”"
case $in_progress in
  ' '*' '*) err "$slug.md: więcej niż jeden wpis [~]:$in_progress" ;;
esac
case $status in
  'gotowy do review' | 'zakończony')
    [ -z "$open_steps" ] || err "$slug.md: status „${status}” przy otwartych krokach:$open_steps" ;;
esac
if [ "$status" = 'zakończony' ] && ! strip_comments "$plan" | grep '^## Podsumowanie' > /dev/null; then
  err "$slug.md: status „zakończony” bez sekcji „## Podsumowanie”"
fi

# --- Scenariusze ---

# Wiersze „ID|treść nagłówka” z podsekcji „### Scenariusze”; plan bez niej (starszy) nie jest sprawdzany.
plan_text=$(strip_comments "$plan" | strip_fences)
if [ "$status" != szkic ] && printf '%s\n' "$plan_text" | grep '^### Scenariusze' > /dev/null; then
  scenarios=$(printf '%s\n' "$plan_text" | awk '
    /^##+ / { inside = ($0 ~ /^### Scenariusze/) }
    inside && /^\*\*S[0-9]+/ { id = $0; sub(/^\*\*/, "", id); sub(/[^S0-9].*$/, "", id); print id "|" $0 }')
  # Odwołania: kolumna z metodą w obu tabelach i pole „scenariusze:” wpisów P*.
  used=" $(printf '%s\n' "$plan_text" | awk '
    /^##+ / { methods = ($0 ~ /^## (Weryfikacja|Co musi zostać zachowane)/) }
    methods && /^\|/ { split($0, cell, "|"); line = cell[3] }
    /^P[0-9]+\..*scenariusze:/ { line = $0; sub(/^.*scenariusze:/, "", line) }
    { while (match(line, /(^|[^A-Za-z0-9_`-])S[0-9]+/)) {
        id = substr(line, RSTART, RLENGTH); sub(/^[^S]*/, "", id); print id
        line = substr(line, RSTART + RLENGTH) }
      line = "" }' | sort -u | tr '\n' ' ')"
  last=$(for f in "$dir"/review/scenarios_r*.md; do
    n=${f##*_r}; printf '%s %s\n' "${n%.md}" "$f"; done | sort -n | sed -n '$s/^[^ ]* //p')
  [ -n "$scenarios" ] || printf '%s\n' "$plan_text" | awk '
    /^##+ / { inside = ($0 ~ /^### Scenariusze/); next } inside && /^\(brak\).*[a-zA-Z]/ { ok = 1 } END { exit !ok }' ||
    err "$slug.md: „Scenariusze” bez scenariuszy i bez „(brak) — powód”"
  defined=' '
  while IFS='|' read -r id head; do
    [ -n "$id" ] || continue
    case $defined in *" $id "*) err "$slug.md: scenariusz $id zdefiniowany więcej niż raz" ;; esac
    defined="$defined$id "
    case $head in
      "**$id · agent**"* | "**$id · użytkownik (powód: "?*')**'*) ;;
      *) err "$slug.md: $id: wykonawca to „agent” albo „użytkownik (powód: …)”" ;;
    esac
    case $used in
      *" $id "*) ;;
      *) warn "$slug.md: $id nie jest metodą żadnego celu ani warunku" ;;
    esac
    if [ "$status" = 'zakończony' ]; then
      result=$([ -f "$last" ] && sed -n "s/^| *$id *| *\\([^|]*\\)|.*/\\1/p" "$last" | sed 's/ *$//')
      case $result in
        'działa' | *'→ D'[0-9]*) ;;
        *) err "$slug.md: plan zakończony, a $id ma wynik: ${result:-brak}" ;;
      esac
    fi
  done <<< "$scenarios"
  for id in $used; do
    case $defined in *" $id "*) ;; *) warn "$slug.md: odwołanie do $id, którego nie ma w „Scenariusze”" ;; esac
  done
fi

for f in "$dir"/review/scenarios_r*.md; do
  [ -f "$f" ] || continue
  name=$(basename "$f")
  grep '^Sprzątanie: w toku' "$f" > /dev/null && warn "$name: sprzątanie niedokończone — agent relay-verifier jeszcze pracuje albo został przerwany"
  while IFS='|' read -r _ id result _ proof _; do
    id=$(trim "$id"); result=$(trim "$result"); proof=$(trim "$proof")
    case $result in
      'działa' | 'nie działa' | 'niesprawdzony' | 'oczekuje' | 'nie działa → D'[0-9]* | 'niesprawdzony → D'[0-9]*) ;;
      *) err "$name: $id ma niedozwolony wynik: $result" ;;
    esac
    case $result:$proof in
      'działa:' | 'działa:—' | 'działa:-' | 'działa:brak') err "$name: $id ma „działa” bez dowodu" ;;
    esac
    # Zrzuty zostają lokalnie, więc w innym klonie ich nie ma; dowód tekstowy musi być.
    while IFS= read -r link; do
      [ -n "$link" ] && [ ! -e "$dir/review/$link" ] || continue
      case $link in
        *.txt | *.md) err "$name: $id: brak pliku dowodu $link" ;;
        *) warn "$name: $id: brak pliku dowodu $link (zrzuty nie trafiają do commita)" ;;
      esac
    done < <(printf '%s\n' "$proof" | grep -o '](\([^)]*\))' | sed 's/^](//; s/)$//')
  done < <(sed 's/\\|/ /g' "$f" | grep '^| *S[0-9][0-9]* *|')
done

# --- Handoffy ---

footer_v2=$(footer "$refs/handoff-template.md" 1)
footer_v1=''
versions=''
for f in "$dir"/*.STEP*.md; do
  [ -f "$f" ] || continue
  name=$(basename "$f")
  id=${name#"$slug".STEP}
  id=${id%.md}
  case $step_ids in
    *" $id "*) ;;
    *) err "$name: brak wpisu realizacyjnego w „Kolejność prac”" ;;
  esac

  handoff=$(strip_comments "$f" | field 'Handoff')
  case $handoff in
    szkic)
      if [ "$id" = "$first_open" ] && [ "$status" != szkic ]; then
        warn "$name: następny krok do realizacji ma „Handoff: szkic” — uzupełnia go sesja tego kroku"
      fi ;;
    gotowy)
      check_fields "$f" "$refs/handoff-template.md"
      # Zamkniętych kroków się nie poprawia, więc sekcje mają znaczenie tylko w otwartych.
      case "$open_steps " in *" $id "*) check_sections "$f" "$refs/handoff-template.md" ;; esac ;;
    '') err "$name: brak linii „Handoff: …”" ;;
    *) err "$name: niedozwolony status handoffu: $handoff" ;;
  esac

  check_links "$f"

  block=$(footer "$f")
  case $block in
    '') err "$name: brak stopki relay-footer" ;;
    '<!-- relay-footer v2 '*)
      versions="$versions 2"
      [ "$block" = "$footer_v2" ] ||
        err "$name: stopka v2 różni się od wzorca w references/handoff-template.md albo coś jest pod nią" ;;
    '<!-- relay-footer v1 '*)
      versions="$versions 1"
      [ -n "$footer_v1" ] || footer_v1=$block
      [ "$block" = "$footer_v1" ] ||
        err "$name: stopka v1 różni się od stopki v1 w pozostałych handoffach" ;;
    *) err "$name: nieznana wersja stopki" ;;
  esac
done
case $versions in
  *1*2* | *2*1*) warn "handoffy mają stopki v1 i v2 — w planie ze stopką v1 zostaje v1" ;;
esac

finish
