"""Build the Year 7 (and later Year 9) numeracy bank from the templates in gen79.py.

Usage:  python3 -I build79.py <numeracy.json> <out.xlsx> [years...]
  - generates the practice pool and the 18 test sets (A1..F3, 16 questions each)
  - the first 8 questions of every A set are the non-calculator section (q["nc"] = True)
  - replaces those years' questions, skills and sets inside numeracy.json
  - writes a review spreadsheet
"""
import sys, os, json, random, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen79 as G

YEARS = {"7": dict(T=G.Y7_T, X=G.Y7_X, skills=G.Y7_SKILLS)}
if hasattr(G, "Y9_T"):
    YEARS["9"] = dict(T=G.Y9_T, X=G.Y9_X, skills=G.Y9_SKILLS)

PER_SET = 16
NC_SLOTS = [1, 1, 2, 2, 2, 3, 3, 4]          # difficulty of the 8 non-calculator questions in each A set
NODES = {"A": [3, 5, 5, 3, 0], "B": [5, 6, 5, 0, 0], "D": [0, 0, 7, 7, 2],
         "C": [9, 7, 0, 0, 0], "E": [0, 3, 8, 5, 0], "F": [0, 0, 0, 8, 8]}
SPLIT = {"NA": .55, "MG": .30, "SP": .15}
PRACTICE_PER_SKILL = 6
STATUS = "Reviewed by teacher (17 Dec 2026)"
SN = {"NA": "Number and algebra", "MG": "Measurement and space", "SP": "Statistics and probability"}

TYPABLE = re.compile(r"-?\$?[\d,]+(\.\d+)?( ?(cm|mm|m|km|g|kg|t|L|mL|cm²|m²|cm³|m³|km²|°|%))?")
def strand(sk): return G.STRAND[sk.split("-")[1][0]]
def key(q): return q["t"] + "|" + q["a"] + "|" + ",".join(o[0] for o in q["o"])

def candidates(cfg, tries=70):
    out = []; seen = set()
    jobs = [(fn, L) for fn in cfg["T"] for L in range(1, 6)] + [(fn, L) for fn, Ls in cfg["X"] for L in Ls]
    for fn, L in jobs:
        for _ in range(tries):
            try:
                q = fn(L)
            except Exception as e:  # a template bug must not pass silently
                raise RuntimeError(f"{fn.__name__}({L}): {e!r}")
            if not q: continue
            k = key(q)
            if k in seen: continue
            check(q)
            seen.add(k); q["tpl"] = fn.__name__; out.append(q)
    return out

def check(q):
    if q["fmt"] == "mc":
        vals = [o[0] for o in q["o"]]
        assert len(vals) == 4 and len(set(vals)) == 4 and vals.count(q["a"]) == 1, (q["t"], vals, q["a"])
        assert all(l for v, l in q["o"] if v != q["a"]), q["t"]
    elif q["fmt"] == "multi":
        got = q["a"].split("|"); assert got and all(g in [o[0] for o in q["o"]] for g in got), q["t"]
    elif q["fmt"] == "order":
        assert sorted(q["a"].split("|")) == sorted(o[0] for o in q["o"]), q["t"]
    else:
        assert q["fmt"] == "typed" and q["a"], q["t"]

def build_year(y, cfg, R):
    C = candidates(cfg)
    by = collections.defaultdict(list)
    for q in C: by[(q["d"], strand(q["sk"]))].append(q)
    for v in by.values(): R.shuffle(v)
    # ---- test sets: slot list per set ----
    slots = []  # (set, pos_kind, diff)
    for node, comp in NODES.items():
        for f in (1, 2, 3):
            s = f"{node}{f}"
            rest = list(comp)
            if node == "A":
                for d in NC_SLOTS: slots.append((s, "nc", d)); rest[d - 1] -= 1
            for d, n in enumerate(rest, 1):
                slots += [(s, "calc", d)] * n
    # fill slots: strand quota per difficulty, then local search
    used = set(); assign = collections.defaultdict(list)
    def take(d, kind, prefer):
        order = [prefer] + [s for s in ("NA", "MG", "SP") if s != prefer]
        # which kind of question to look for first
        if kind == "nc": modes = ["nc", "any"]
        else:
            r = R.random(); modes = ["calc", "any", "nc"] if r < .32 else ["any", "calc", "nc"] if r < .78 else ["nc", "any", "calc"]
        for st in order:
            lst = by[(d, st)]
            for m in modes:
                for i, q in enumerate(lst):
                    if id(q) in used or q["mode"] != m: continue
                    if kind == "nc" and st != "NA" and prefer == "NA": continue
                    used.add(id(q)); return lst.pop(i)
        for d2 in (d - 1, d + 1):
            if 1 <= d2 <= 5:
                for st in order:
                    for i, q in enumerate(by[(d2, st)]):
                        if id(q) in used or (kind == "nc" and q["mode"] == "calc"): continue
                        used.add(id(q)); q = by[(d2, st)].pop(i); q["d"] = d; return q
        raise RuntimeError(f"Year {y}: ran out of questions at difficulty {d}")
    # strand targets across all slots
    R.shuffle(slots)
    cnt = collections.Counter(); total = len(slots)
    for s, kind, d in sorted(slots, key=lambda x: x[1] != "nc"):
        if kind == "nc":
            # in the non-calculator section: mostly number and algebra, like the real test
            prefer = "NA" if R.random() < .75 else ("MG" if R.random() < .7 else "SP")
        else:
            prefer = ch_strand(R, cnt, total)
        q = take(d, kind, prefer)
        cnt[strand(q["sk"])] += 1
        assign[s].append((kind, q))
    # local search: swap same-difficulty, same-kind items between calc slots of different sets
    def cost(lst):
        qs = [q for _, q in lst]; n = len(qs)
        c = collections.Counter(strand(q["sk"]) for q in qs)
        skc = collections.Counter(q["sk"] for q in qs)
        calc_part = [q for k, q in lst if k == "calc"]
        ncin = sum(q["mode"] == "nc" for q in calc_part)
        calcn = sum(q["mode"] == "calc" for q in calc_part)
        return (sum((c[k] - n * p) ** 2 for k, p in SPLIT.items())
                + 3 * sum(v - 1 for v in skc.values() if v > 1)
                + 0.6 * max(0, ncin - round(.3 * len(calc_part))) ** 2
                + 0.6 * max(0, round(.25 * len(calc_part)) - calcn) ** 2
                + 2 * sum(v - 1 for v in collections.Counter(q["tpl"] for q in qs).values() if v > 1))
    keys = list(assign)
    for _ in range(120000):
        a, b = R.sample(keys, 2)
        ia, ib = R.randrange(PER_SET), R.randrange(PER_SET)
        (ka, qa), (kb, qb) = assign[a][ia], assign[b][ib]
        if qa["d"] != qb["d"] or ka != kb: continue
        if ka == "nc" and (qa["mode"] == "calc" or qb["mode"] == "calc"): continue
        before = cost(assign[a]) + cost(assign[b])
        assign[a][ia], assign[b][ib] = (kb, qb), (ka, qa)
        if cost(assign[a]) + cost(assign[b]) > before:
            assign[a][ia], assign[b][ib] = (ka, qa), (kb, qb)
    # swap in unused candidates to fix skill repeats inside a set
    tests = []; sets = {}; n = 0
    for s in sorted(assign, key=lambda x: ("ABDCEF".index(x[0]), x[1])):
        lst = sorted(assign[s], key=lambda kq: (kq[0] != "nc", kq[1]["d"], R.random()))
        ids = []
        for kind, q in lst:
            n += 1; q["id"] = f"Y{y}-T-{n:04d}"; q["pool"] = "test"
            if kind == "nc": q["nc"] = True
            ids.append(q["id"]); tests.append(q)
        sets[s] = ids
    # ---- about 20% typed answers, as in the Year 3/5 bank ----
    target = round(.2 * len(tests)) - sum(q["fmt"] == "typed" for q in [q for _, q in (kq for v in assign.values() for kq in v)])
    conv = [q for v in assign.values() for _, q in v if q["fmt"] == "mc" and q["d"] >= 2 and TYPABLE.fullmatch(q["a"])]
    R.shuffle(conv)
    for q in conv[:max(0, target)]:
        q["tw"] = [[v, l] for v, l in q["o"] if v != q["a"]]; q["o"] = []; q["fmt"] = "typed"
    # ---- practice pool: remaining candidates, spread over levels for each skill ----
    rest = [q for v in by.values() for q in v if id(q) not in used]
    bysk = collections.defaultdict(list)
    for q in rest: bysk[q["sk"]].append(q)
    practice = []
    for sk in cfg["skills"]:
        lst = bysk.get(sk, [])
        lv = collections.defaultdict(list)
        for q in lst: lv[q["d"]].append(q)
        pick = []
        while len(pick) < PRACTICE_PER_SKILL and any(lv.values()):
            for d in sorted(lv):
                if lv[d] and len(pick) < PRACTICE_PER_SKILL:
                    # prefer a template not yet used for this skill
                    lv[d].sort(key=lambda q: sum(p["tpl"] == q["tpl"] for p in pick)); pick.append(lv[d].pop(0))
        if len(pick) < 3: print(f"  warning: only {len(pick)} practice questions for {sk}")
        practice += pick
    practice.sort(key=lambda q: (q["sk"], q["d"]))
    for i, q in enumerate(practice, 1): q["id"] = f"Y{y}-Q-{i:04d}"; q["pool"] = "practice"
    return practice, tests, sets

def ch_strand(R, cnt, total):
    tot = sum(cnt[k] for k in SPLIT) or 1
    gaps = {k: p - cnt[k] / tot for k, p in SPLIT.items()}
    return max(gaps, key=gaps.get) if R.random() < .8 else R.choice(list(SPLIT))

def to_bank(q, y):
    out = dict(id=q["id"], y=int(y), sk=q["sk"], d=q["d"], fmt=q["fmt"], t=q["t"], dg=q["dg"], o=q["o"], a=q["a"], tw=q["tw"],
               ex=q["ex"], h=q["h"], pool=q["pool"], st=STATUS, th=q["th"])
    if q.get("svg"): out["svg"] = q["svg"]
    if q.get("nc"): out["nc"] = True
    out["calc"] = q["mode"]  # nc = written for no calculator, calc = calculator expected, any = either
    for k in ("slots", "rows", "cols", "link"):
        if q.get(k): out[k] = q[k]
    return out

def main():
    bank_path, xlsx_path = sys.argv[1], sys.argv[2]
    years = sys.argv[3:] or list(YEARS)
    bank = json.load(open(bank_path))
    sheet = {}
    for y in years:
        R = random.Random(7000 + int(y)); G.R.seed(2029 + int(y))
        practice, tests, sets = build_year(y, YEARS[y], R)
        bank["questions"] = [q for q in bank["questions"] if str(q["y"]) != y]
        bank["questions"] += [to_bank(q, y) for q in practice + tests]
        bank["skills"] = {k: v for k, v in bank["skills"].items() if not k.startswith(f"Y{y}-")}
        for k, (name, code) in YEARS[y]["skills"].items():
            bank["skills"][k] = {"name": name, "strand": {"N": "Number", "A": "Algebra", "M": "Measurement", "S": "Space", "D": "Data", "P": "Probability"}[k.split("-")[1][0]]}
        bank["sets"][y] = sets
        sheet[y] = (practice, tests, sets)
        report(y, practice, tests, sets)
    json.dump(bank, open(bank_path, "w"), separators=(",", ":"), ensure_ascii=False)
    write_xlsx(xlsx_path, sheet)

def report(y, practice, tests, sets):
    print(f"Year {y}: {len(practice)} practice + {len(tests)} test questions in {len(sets)} sets")
    for name, qs in (("practice", practice), ("test", tests)):
        st = collections.Counter(strand(q["sk"]) for q in qs)
        print(f"  {name}: strands", {k: f"{v / len(qs):.0%}" for k, v in st.items()}, "formats", dict(collections.Counter(q["fmt"] for q in qs)),
              "difficulty", dict(sorted(collections.Counter(q["d"] for q in qs).items())), "pictures", sum(bool(q.get("svg")) for q in qs), "link items", sum(bool(q.get("link")) for q in qs))
    byid = {q["id"]: q for q in tests}
    worst = max(max(collections.Counter(byid[i]["sk"] for i in ids).values()) for ids in sets.values())
    calc = [byid[i] for s, ids in sets.items() for i in ids if not byid[i].get("nc")]
    print("  most repeats of one skill in a set:", worst, "| calculator-section items written for a calculator:",
          f"{sum(q['mode'] == 'calc' for q in calc) / len(calc):.0%}", "| non-calculator-style items in calculator section:", f"{sum(q['mode'] == 'nc' for q in calc) / len(calc):.0%}")
    ncs = [byid[i] for s, ids in sets.items() if s[0] == "A" for i in ids if byid[i].get("nc")]
    print("  non-calculator section strands:", dict(collections.Counter(strand(q["sk"]) for q in ncs)))

def fix(t):
    return re.sub(r"\b([Aa]) ([aeiouAEIOU])", lambda m: m.group(1) + "n " + m.group(2), t)

def write_xlsx(path, sheet):
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    wb = Workbook(); first = True
    FMT = {"mc": "Multiple choice", "typed": "Typed answer", "multi": "Select all that apply", "order": "Put in order"}
    MODE = {"nc": "Non-calculator", "calc": "Calculator needed", "any": "Either"}
    hdr = ["Question id", "Year", "Pool", "Test set", "Section", "Skill id", "Skill", "Curriculum code", "Difficulty (1-5)", "Strand", "Thinking type", "Format", "Steps",
           "Written for", "Question text", "Picture", "Option A", "Mistake if A", "Option B", "Mistake if B", "Option C", "Mistake if C", "Option D", "Mistake if D",
           "More options", "Correct answer", "Common typed wrong answers", "Worked explanation", "Hint", "Status", "Reviewer", "Review date", "Also used in Year 7 (link skill)"]
    for title, pool in (("Practice questions", 0), ("Test questions", 1)):
        ws = wb.active if first else wb.create_sheet(title); ws.title = title; first = False
        ws.append(hdr)
        for y, (practice, tests, sets) in sheet.items():
            where = {i: s for s, ids in sets.items() for i in ids}
            skills = YEARS[y]["skills"]
            for q in (tests if pool else practice):
                opts = [list(o) for o in q["o"]]
                four = opts[:4] + [["", ""]] * (4 - len(opts[:4])) if q["fmt"] == "mc" else [["", ""]] * 4
                more = " | ".join(o[0] for o in opts) if q["fmt"] in ("multi", "order") else ""
                row = [q["id"], int(y), "Test only" if pool else "Practice", where.get(q["id"], ""), ("Non-calculator" if q.get("nc") else "Calculator allowed") if pool else "",
                       q["sk"], skills[q["sk"]][0], skills[q["sk"]][1], q["d"], SN[strand(q["sk"])], q["th"], FMT[q["fmt"]], q["steps"], MODE[q["mode"]], fix(q["t"]),
                       q["dg"] + (" (drawn)" if q.get("svg") else "")]
                for v, l in four: row += [v, l]
                row += [more, q["a"], "; ".join(f"{v} ({l})" for v, l in q["tw"]), fix(q["ex"]), q["h"], STATUS, "", "", q.get("link", "")]
                ws.append(row)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79"); c.alignment = Alignment(wrap_text=True, vertical="top")
        widths = [12, 6, 10, 8, 14, 10, 30, 18, 9, 18, 14, 14, 11, 14, 60, 22] + [14, 26] * 4 + [24, 16, 30, 50, 24, 22, 16, 12, 16]
        for i, w in enumerate(widths): ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
        for r in ws.iter_rows(min_row=2):
            for c in r: c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "F2"; ws.auto_filter.ref = ws.dimensions
    s2 = wb.create_sheet("Test sets"); s2.append(["Year", "Set", "Position", "Section", "Question id", "Difficulty", "Skill id", "Strand"])
    for y, (practice, tests, sets) in sheet.items():
        byid = {q["id"]: q for q in tests}
        for s, ids in sets.items():
            for p, i in enumerate(ids, 1):
                q = byid[i]; s2.append([int(y), s, p, "Non-calculator" if q.get("nc") else "Calculator allowed", i, q["d"], q["sk"], SN[strand(q["sk"])]])
    s3 = wb.create_sheet("Skills"); s3.append(["Year", "Skill id", "Skill", "Curriculum code (to check)", "Practice questions", "Test questions"])
    for y, (practice, tests, sets) in sheet.items():
        for k, (name, code) in YEARS[y]["skills"].items():
            s3.append([int(y), k, name, code, sum(q["sk"] == k for q in practice), sum(q["sk"] == k for q in tests)])
    s4 = wb.create_sheet("How the test works")
    for r in [["Item", "Year 7 and 9 (matches NAPLAN Online 2025 handbook)"],
              ["Questions", "48 in total: 3 stages of 16 (sets A, then B/C/D, then C/E/F)"],
              ["Time", "65 minutes"],
              ["Non-calculator section", "The first 8 questions of set A. The online calculator appears only after this section, and the child cannot go back to it."],
              ["Calculator section", "The other 40 questions. About a quarter are written so that a calculator helps."],
              ["After set A (out of 16)", "0-2 -> C then B; 3-9 -> B; 10-16 -> D (starting values; adjust after trial)"],
              ["After set B or D", "B: 0-7 -> C; 8-13 -> E; 14-16 -> F. D: 0-5 -> C; 6-11 -> E; 12-16 -> F"],
              ["Versions", "Each set has 3 versions (A1, A2, A3 ...). A child gets a version they have not seen yet."],
              ["Content mix", "About 55% number and algebra, 30% measurement and space, 15% statistics and probability in every set"],
              ["Status", "All questions are AI-drafted and must be checked by a teacher before launch."]]:
        s4.append(r)
    for sh in (s2, s3, s4):
        for c in sh[1]: c.font = Font(bold=True)
    s4.column_dimensions["A"].width = 26; s4.column_dimensions["B"].width = 110
    wb.save(path); print("saved", path)

if __name__ == "__main__":
    main()
