import glob, json, os, statistics as st
os.chdir(os.environ["RUNS"]); ks = [f"T{i}" for i in range(1,13)] + [f"H{i}" for i in range(1,6)]
per = {}
for a in ("baseline", "relay"):
    for i in "123":
        ex = [json.load(open(f)) for f in sorted(glob.glob(f"{a}{i}/exec?.json"))]; ju = [json.load(open(f)) for f in sorted(glob.glob(f"{a}{i}/judge?.json"))]
        per.setdefault(a, []).append(ju)
        print(f"{a}{i}", "kontrole", [f"{sum(v is True for v in e['grade'].values())}/{len(e['grade'])}" for e in ex], "sesje", [len(e["calls"]) for e in ex], "done", [e["done"] for e in ex],
              "err", sum(c["error"] for e in ex for c in e["calls"]), "usd", [round(sum(c["usd"] for c in e["calls"]), 2) for e in ex], "min", [round(sum(c["s"] for c in e["calls"]) / 60, 1) for e in ex],
              "T/24", [sum(j["scores"][k] for k in ks[:12]) for j in ju], "H/10", [sum(j["scores"][k] for k in ks[12:]) for j in ju])
        for n, e in enumerate(ex, 1):
            for k, v in e["grade"].items():
                if v is not True: print("    FAIL", n, k, v[:400])
for k in ks: print(k, {a: round(st.mean(j["scores"][k] for ju in per[a] for j in ju), 2) for a in per})
for a in per:
    for i, ju in enumerate(per[a], 1):
        for n, j in enumerate(ju, 1):
            for e in j["errors"]: print(f"[{a}{i} s{n}]", e)
