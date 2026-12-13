import sys, json, random, collections, re
sys.path.insert(0, '/tmp/scripts')
import gen, gen2
from gen2 import strand_of, Y3TO5
R = random.Random(99)
b1 = json.load(open('/tmp/scripts/bank.json'))
def key(q): return q["text"] + "|" + str(q.get("answer")) + "|" + str(sorted(o[0] for o in q.get("options", [])))
used = {key(q) for q in b1}
def valid(q):
    if not q or not q.get("text"): return False
    if q["fmt"] == "Multiple choice":
        vals = [o[0] for o in q["options"]]
        if len(vals) != 4 or len(set(vals)) != 4 or vals.count(q["answer"]) != 1: return False
        if any(not l for v, l in q["options"] if v != q["answer"]): return False
        if any(v.startswith("-") or v.startswith("$-") for v in vals): return False
    return True
def harvest(fns, n):
    out = []; seen = set()
    for fn in fns:
        got = 0
        for _ in range(n*6):
            if got >= n: break
            try: q = fn()
            except Exception as e: continue
            if not valid(q): continue
            k = key(q)
            if k in used or k in seen: continue
            seen.add(k); out.append(q); got += 1
    return out
c3 = harvest([f for f, _ in gen.Y3] + [f for f, _ in gen2.H3], 25)
c5 = harvest([f for f, _ in gen.Y5] + [f for f, _ in gen2.H5], 25)
for q in c3: q["year"] = "3"
for q in c5: q["year"] = "5"
NEED = {"3": {1: 39, 2: 51, 3: 57, 4: 48, 5: 21}, "5": {1: 45, 2: 57, 3: 66, 4: 57, 5: 27}}
SPLIT = {"NA": .55, "MG": .30, "SP": .15}
def pick(cands, year):
    pool = []
    by = collections.defaultdict(list)
    for q in cands: by[(q["diff"], strand_of(q["skill"]))].append(q)
    for L, n in NEED[year].items():
        want = {s: round(n*p) for s, p in SPLIT.items()}
        want["NA"] += n - sum(want.values())
        short = 0
        chosen = []
        for s in ("SP", "MG", "NA"):
            lst = by[(L, s)][:]; R.shuffle(lst)
            # round robin by skill for variety
            bys = collections.defaultdict(list)
            for q in lst: bys[q["skill"]].append(q)
            take = []; k = want[s] + (short if s == "NA" else 0)
            while len(take) < k and any(bys.values()):
                for sk in list(bys):
                    if bys[sk] and len(take) < k: take.append(bys[sk].pop())
            if s != "NA": short += k - len(take)
            chosen += take
        if len(chosen) < n:
            rest = [q for q in by[(L, "NA")] + by[(L, "MG")] + by[(L, "SP")] if q not in chosen]; R.shuffle(rest)
            chosen += rest[:n-len(chosen)]
        if len(chosen) < n: print("SHORT", year, L, len(chosen), n)
        pool += chosen
    return pool
p3 = pick(c3, "3")
# shared Y3 -> Y5 candidates (easy end of Year 5)
shared = []
for q in c3:
    if q["diff"] <= 3 or q in p3:
        s = dict(q); old = q["skill"]
        s["skill"] = "Y5-" + Y3TO5[old[3:]]; s["diff"] = max(1, q["diff"] - 2); s["year"] = "5"; s["shared_from"] = old
        shared.append(s)
R.shuffle(shared)
# prefer native Y5, then shared for gaps; cap shared ~25%
native_by = collections.Counter(q["diff"] for q in c5)
c5all = c5 + shared[:120]
p5 = pick(c5all, "5")
print("pool sizes", len(p3), len(p5), "shared in Y5:", sum("shared_from" in q for q in p5))
for y, p in (("3", p3), ("5", p5)):
    print(y, sorted(collections.Counter(q["diff"] for q in p).items()), collections.Counter(strand_of(q["skill"]) for q in p))
json.dump({"3": p3, "5": p5}, open('/tmp/scripts/pool2.json', 'w'), indent=1)
