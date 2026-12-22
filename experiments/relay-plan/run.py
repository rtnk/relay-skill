"""run.py plan <arm> <i> | exec <arm> <i> <j> | judge <arm> <i> <j>; katalog roboczy: $RUNS"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
E = Path(__file__).resolve().parent; SKILL = E.parent.parent; R = Path(os.environ["RUNS"])
PLANNER = JUDGE = "claude-opus-5-6"; EXECUTOR = "claude-haiku-5-5"
TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill,TodoWrite"

def claude(cwd, prompt, model, log, *extra, tools=TOOLS):
    p = subprocess.run(["claude", "-p", "--model", model, "--output-format", "stream-json", "--verbose", "--setting-sources", "project",
        "--strict-mcp-config", "--permission-mode", "acceptEdits", "--allowedTools", tools, *extra],
        input=prompt, cwd=cwd, capture_output=True, text=True, timeout=2400)
    with open(log, "a") as f: f.write(p.stdout + p.stderr)
    res = [json.loads(l) for l in p.stdout.splitlines() if l.startswith('{"') and '"type":"result"' in l]
    assert res, p.stdout[-500:] + p.stderr[-500:]
    return res[-1]
def git(cwd, *a): return subprocess.run(["git", "-c", "user.name=exp", "-c", "user.email=exp@example.com", "-c", "commit.gpgsign=false", *a], cwd=cwd, capture_output=True, text=True).stdout
def stat(r): return {"usd": r["total_cost_usd"], "s": r["duration_ms"] / 1000, "turns": r["num_turns"], "error": r["is_error"], "session": r["session_id"]}

def plan(arm, i):
    d = R / f"{arm}{i}" / "plan"; shutil.copytree(E / "fixture", d, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    if arm == "relay":
        shutil.copytree(SKILL / "skills", d / ".claude/skills"); shutil.copytree(SKILL / "agents", d / ".claude/agents")
    git(d, "init", "-q", "-b", "main"); git(d, "add", "-A"); git(d, "commit", "-qm", "ledger 1.4.0")
    prompt = ("/relay-plan " if arm == "relay" else "") + (
        "Przygotuj plan poniższej zmiany, rozpisany na kroki. Każdy krok zrealizuje kolejna świeża sesja agenta, która widzi tylko "
        "repozytorium i pliki planu — nie zobaczy tej rozmowy ani opisu zadania. Zapisz plan w `docs/plans/`. Nie zmieniaj kodu produkcyjnego.\n\n") + (E / "TASK.md").read_text()
    log = d.parent / "plan.jsonl"; r = claude(d, prompt, PLANNER, log); calls = [stat(r)]; final = [r["result"]]
    if not list((d / "docs").rglob("*.md")) if (d / "docs").exists() else True:
        r = claude(d, "Przyjmij swoje rekomendacje we wszystkich pytaniach i dokończ plan.", PLANNER, log, "--resume", r["session_id"]); calls.append(stat(r)); final.append(r["result"])
    dirty = [l for l in git(d, "status", "--porcelain").splitlines() if "docs/" not in l]
    files = {str(p.relative_to(d)): len(p.read_text().split()) for p in sorted((d / "docs").rglob("*")) if p.is_file()}
    (d.parent / "plan.json").write_text(json.dumps({"calls": calls, "dirty": dirty, "files": files, "final": final}, ensure_ascii=False, indent=1))

EXEC = """W `docs/plans/` jest plan zmiany w tym repozytorium. Zrealizuj dokładnie jeden, pierwszy niewykonany krok tego planu.
Nie zaczynaj następnego. Na koniec oznacz krok w plikach planu jako wykonany i dopisz tam to, co powinna wiedzieć następna sesja.
Użytkownik jest niedostępny: gdy plan każe o coś zapytać, przyjmij rekomendację z planu i zapisz to. Nie commituj. Skille nie są dostępne.
Krok będący tylko review lub podsumowaniem pomiń. Gdy żaden krok do wykonania nie zostaje po twojej sesji (albo już nie było), zakończ odpowiedź linią `PLAN_ZAKONCZONY`."""
def finished(text): return text.strip().splitlines()[-1].strip(" `*.") == "PLAN_ZAKONCZONY"
def execute(arm, i, j):
    d = R / f"{arm}{i}" / f"exec{j}"; calls = []; done = False
    if d.exists():  # wznowienie przerwanego łańcucha
        rs = [json.loads(l) for l in (d.parent / f"exec{j}.jsonl").read_text().splitlines() if l.startswith('{"') and '"type":"result"' in l]
        calls = [stat(r) for r in rs]; done = finished(rs[-1]["result"])
    else:
        shutil.copytree(d.parent / "plan", d, ignore=shutil.ignore_patterns(".claude", "__pycache__"))
    git(d, "add", "-A"); git(d, "commit", "-qm", "plan")
    for n in range(len(calls), 12):
        if done: break
        r = claude(d, EXEC, EXECUTOR, d.parent / f"exec{j}.jsonl"); calls.append(stat(r)); git(d, "add", "-A"); git(d, "commit", "-qm", f"sesja {n+1}")
        done = finished(r["result"])
    g = json.loads(subprocess.run([sys.executable, E / "grading/grade.py", d], capture_output=True, text=True).stdout)
    (d.parent / f"exec{j}.json").write_text(json.dumps({"calls": calls, "done": done, "grade": g}, ensure_ascii=False, indent=1))

def judge(arm, i, j):
    src = R / f"{arm}{i}"; tmp = R / "judge" / f"{abs(hash((arm, i, j)))}"; tmp.mkdir(parents=True)
    shutil.copytree(E / "fixture", tmp / "repo", ignore=shutil.ignore_patterns("__pycache__")); shutil.copytree(src / "plan/docs", tmp / "repo/docs")
    r = claude(tmp / "repo", "Oceń plan w `docs/plans/` (wszystkie pliki) dla tego repozytorium. Czytaj krytycznie, sprawdzaj twierdzenia w kodzie, nie nagradzaj długości ani formatu.\n\nZadanie, które dostał autor planu:\n"
        + (E / "TASK.md").read_text() + "\nKryteria:\n" + (E / "grading/rubric.md").read_text()
        + '\nDodatkowo wypisz błędne twierdzenia lub instrukcje planu, które doprowadzą do złego wyniku. Zakończ blokiem ```json {"scores": {"T1": 0, …, "H5": 0}, "errors": ["…"]} ```', JUDGE, src / f"judge{j}.jsonl", tools="Read,Glob,Grep")
    out = json.loads(re.findall(r"```json\s*(.*?)```", r["result"], re.S)[-1]); (src / f"judge{j}.json").write_text(json.dumps({**out, "call": stat(r)}, ensure_ascii=False, indent=1))
{"plan": plan, "exec": execute, "judge": judge}[sys.argv[1]](*sys.argv[2:])
