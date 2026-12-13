import sys, json, random, collections, re
sys.path.insert(0, '/tmp/scripts')
import gen, gen2
from gen2 import strand_of
R = random.Random(11)
o = json.load(open('/tmp/scripts/pool2_final.json'))
b1 = json.load(open('/tmp/scripts/bank.json'))
def key(q): return q["text"] + "|" + str(q.get("answer"))
used = {key(q) for q in b1} | {key(q) for y in o for q in o[y]}
PLAN = {"3": {1: (8, gen2.sp3_l1), 2: (1, gen2.sp3_mid(2)), 3: (1, gen2.sp3_mid(3)), 4: (1, gen2.h3_table_two), 5: (2, gen2.sp3_l5)},
        "5": {1: (1, gen2.sp3_l1), 2: (3, gen2.sp5_l2), 3: (1, gen2.y5_d03 if False else gen.y5_d01), 4: (1, gen2.h5_chance_fraction), 5: (3, gen2.sp5_l5)}}
# Y3 L1: 8? recompute exact swaps needed
need = {"3": {1: 3, 2: 1, 3: 1, 4: 1, 5: 2}, "5": {1: 1, 2: 3, 3: 1, 4: 1, 5: 3}}
spares = []
for y in "35":
    pool = o[y]
    sets = collections.defaultdict(list)
    for q in pool: sets[q["set"]].append(q)
    for L, n in need[y].items():
        fn = PLAN[y][L][1]; made = 0; tries = 0
        while made < n and tries < 500:
            tries += 1
            q = fn()
            if not q or key(q) in used: continue
            if q["fmt"] == "Multiple choice" and (len({v for v, _ in q["options"]}) != 4): continue
            q["diff"] = L
            if y == "5" and q["skill"].startswith("Y3-"):
                q["shared_from"] = q["skill"]; q["skill"] = "Y5-" + gen2.Y3TO5[q["skill"][3:]]
            # find NA item at level L in the set with fewest SP
            cands = [p for p in pool if p["diff"] == L and strand_of(p["skill"]) == "NA" and p["set"][0] not in "ACB" or (p["diff"] == L and strand_of(p["skill"]) == "NA")]
            cands = [p for p in pool if p["diff"] == L and strand_of(p["skill"]) == "NA"]
            cands.sort(key=lambda p: (sum(strand_of(x["skill"]) == "SP" for x in sets[p["set"]]), -sum(strand_of(x["skill"]) == "NA" for x in sets[p["set"]]), R.random()))
            old = cands[0]; idx = pool.index(old)
            for f in ("id", "set", "pos"): q[f] = old[f]
            q["thinking"] = "Problem-solving" if q["steps"] == "Multi-step" else "Understanding"
            pool[idx] = q; sets[old["set"]] = [q if x is old else x for x in sets[old["set"]]]
            old["year"] = y; spares.append(old); used.add(key(q)); made += 1
        if made < n: print("short", y, L, made, n)
    c = collections.Counter(strand_of(q["skill"]) for q in pool)
    print(y, len(pool), {k: f"{v} ({v/len(pool):.0%})" for k, v in c.items()})
json.dump(o, open('/tmp/scripts/pool2_final.json', 'w'), indent=1)
json.dump(spares, open('/tmp/scripts/spares.json', 'w'), indent=1)
