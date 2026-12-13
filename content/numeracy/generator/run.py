import sys; sys.path.insert(0, '/tmp/scripts')
import gen, json
out = []; problems = []
for year, plan in (("3", gen.Y3), ("5", gen.Y5)):
    seen = set(); n = 0
    for fn, cnt in plan:
        got = 0; tries = 0
        while got < cnt and tries < 400:
            tries += 1
            try: q = fn()
            except Exception as e: problems.append(f"{fn.__name__}: {e!r}"); continue
            key = q["text"] + "|" + str(q.get("answer")) + "|" + str(sorted(o[0] for o in q.get("options", []))) if q else None
            if not q or not q["text"] or key in seen: continue
            if q["fmt"] == "Multiple choice":
                vals = [o[0] for o in q["options"]]
                if len(vals) != 4 or len(set(vals)) != 4 or vals.count(q["answer"]) != 1: continue
                if any(not l for v, l in q["options"] if v != q["answer"]): continue
                if any(v.startswith("-") or v.startswith("$-") for v in vals): continue
            seen.add(key); got += 1; n += 1
            q["id"] = f"Y{year}-Q-{n:04d}"; q["year"] = year; out.append(q)
        if got < cnt: problems.append(f"{fn.__name__}: only {got}/{cnt}")
json.dump(out, open('/tmp/scripts/bank.json', 'w'), indent=1)
print(len(out), problems[:20])
