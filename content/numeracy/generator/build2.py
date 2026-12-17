import sys, json, random, collections, re
sys.path.insert(0, '/tmp/scripts')
from gen2 import strand_of
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
R = random.Random(7)
P = json.load(open('/tmp/scripts/pool2.json'))
codes = dict(l.strip().split("\t") for l in open('/tmp/scripts/codes.txt'))
def fix(t):
    t = re.sub(r"\b([Aa]) ([aeiouAEIOU])", lambda m: m.group(1)+"n "+m.group(2), t)
    return re.sub(r"\b1 paw pictures", "1 paw picture", t)
def thinking(q):
    sk = q["skill"][3:]; t = q["text"]
    if q["steps"] == "Multi-step": return "Problem-solving"
    if sk in ("A-01", "A-03", "A-04", "S-04", "P-02") or q["diff"] == 5 or t.startswith(("Which list", "When you add", "A normal dice", "Bag A")): return "Reasoning"
    if re.match(r"^[\d□$]", t) or t.startswith(("Round", "What is half", "Which number is the largest", "What is ", "Which decimal", "Which fraction")) and q["diff"] <= 3: return "Fluency"
    if q["diff"] <= 2 and sk in ("N-04", "N-05", "N-06", "N-07", "N-08", "N-10", "N-12", "N-11", "A-01", "A-02", "A-04", "A-05", "N-01", "N-02", "M-04", "N-15"): return "Fluency"
    return "Understanding"
NODES = {"3": {"A": [3, 4, 4, 1, 0], "B": [3, 5, 4, 0, 0], "D": [0, 0, 5, 6, 1], "C": [7, 5, 0, 0, 0], "E": [0, 3, 6, 3, 0], "F": [0, 0, 0, 6, 6]},
         "5": {"A": [3, 5, 4, 2, 0], "B": [4, 5, 5, 0, 0], "D": [0, 0, 6, 6, 2], "C": [8, 6, 0, 0, 0], "E": [0, 3, 7, 4, 0], "F": [0, 0, 0, 7, 7]}}
out = {}; sets = []
for y in "35":
    pool = P[y]
    # typed conversion to ~20%
    typed = sum(q["fmt"] == "Typed answer" for q in pool)
    cands = [q for q in pool if q["fmt"] == "Multiple choice" and q["diff"] >= 2 and re.fullmatch(r"\$?\d+(\.\d\d)?( [a-zA-Z²°]+)?", q["answer"])]
    R.shuffle(cands)
    for q in cands[:max(0, round(.2*len(pool)) - typed)]:
        q["typed_wrong"] = "; ".join(f"{v} ({l})" for v, l in q["options"] if v != q["answer"]); q["options"] = []; q["fmt"] = "Typed answer"
    for q in pool: q["thinking"] = thinking(q)
    # assemble 3 forms x 6 nodes
    slots = collections.defaultdict(list)  # level -> [(node, form)]
    for node, comp in NODES[y].items():
        for f in (1, 2, 3):
            for L, c in enumerate(comp, 1): slots[L] += [(node, f)] * c
    bylevel = collections.defaultdict(list)
    for q in pool: bylevel[q["diff"]].append(q)
    assign = collections.defaultdict(list)
    for L, sl in slots.items():
        items = bylevel[L]
        # interleave strands
        groups = collections.defaultdict(list)
        for q in items: groups[strand_of(q["skill"])].append(q)
        for g in groups.values(): R.shuffle(g)
        inter = []
        while any(groups.values()):
            for s in ("NA", "MG", "NA", "SP", "NA", "MG"):
                if groups[s]: inter.append(groups[s].pop())
        uniq = sorted(set(sl), key=lambda x: (x[0], x[1])); R.shuffle(uniq)
        need = collections.Counter(sl); i = 0
        order = []
        while len(order) < len(sl):
            for u in uniq:
                if need[u] > 0: order.append(u); need[u] -= 1
        assert len(order) == len(inter), (y, L, len(order), len(inter))
        for u, q in zip(order, inter): assign[u].append(q)
    # local search: balance strands and avoid repeated skills within a set
    def cost(lst):
        c = collections.Counter(strand_of(q["skill"]) for q in lst); n_ = len(lst)
        sk = collections.Counter(q["skill"] for q in lst)
        return sum((c[k] - n_*p)**2 for k, p in (("NA", .55), ("MG", .30), ("SP", .15))) + 3*sum(v-1 for v in sk.values() if v > 1)
    keys = list(assign)
    for it in range(60000):
        a, b = R.sample(keys, 2)
        ia, ib = R.randrange(len(assign[a])), R.randrange(len(assign[b]))
        qa, qb = assign[a][ia], assign[b][ib]
        if qa["diff"] != qb["diff"]: continue
        before = cost(assign[a]) + cost(assign[b])
        assign[a][ia], assign[b][ib] = qb, qa
        if cost(assign[a]) + cost(assign[b]) > before: assign[a][ia], assign[b][ib] = qa, qb
    n = 0
    for (node, f) in sorted(assign, key=lambda x: ("ABDCEF".index(x[0]), x[1])):
        qs = sorted(assign[(node, f)], key=lambda q: (q["diff"], R.random()))
        for pos, q in enumerate(qs, 1):
            n += 1; q["id"] = f"Y{y}-T-{n:04d}"; q["set"] = f"{node}{f}"; q["pos"] = pos
            sets.append((y, f"{node}{f}", pos, q["id"], q["diff"], q["skill"], strand_of(q["skill"])))
    out[y] = sorted(pool, key=lambda q: q["id"])
json.dump(out, open('/tmp/scripts/pool2_final.json', 'w'), indent=1)
# checks
for y in "35":
    pool = out[y]
    print(y, "typed", sum(q['fmt'] == 'Typed answer' for q in pool), "/", len(pool), collections.Counter(q['thinking'] for q in pool))
    persets = collections.defaultdict(list)
    for q in pool: persets[q["set"]].append(q)
    worst = max(max(collections.Counter(q["skill"] for q in v).values()) for v in persets.values())
    st = [collections.Counter(strand_of(q['skill']) for q in v) for v in persets.values()]
    print("  sets", len(persets), "max same skill in a set", worst, "NA range", min(s['NA'] for s in st), max(s['NA'] for s in st), "SP range", min(s['SP'] for s in st), max(s['SP'] for s in st))
# xlsx
wb = Workbook(); ws = wb.active; ws.title = "Test questions"
hdr = ["Question id", "Year", "Test set", "Position in set", "Skill id", "Curriculum code", "Difficulty (1-5)", "Strand", "Thinking type", "Format", "Steps", "Question text", "Diagram needed",
       "Option A", "Mistake if A", "Option B", "Mistake if B", "Option C", "Mistake if C", "Option D", "Mistake if D", "Correct answer", "Common typed wrong answers", "Worked explanation", "Hint", "Link item (also Year 3 level)", "Pool", "Status"]
ws.append(hdr)
SN = {"NA": "Number and algebra", "MG": "Measurement and space", "SP": "Statistics and probability"}
for y in "35":
    for q in out[y]:
        if q.get("typed_wrong"):
            q["typed_wrong"] = "; ".join(p for p in q["typed_wrong"].split("; ") if p and not p.startswith(q["answer"] + " (") and not p.startswith(" ("))
        q["answer"] = q["answer"].replace(" °", "°"); q["options"] = [(v.replace(" °", "°"), l) for v, l in q["options"]]
        opts = q["options"] + [("", "")]*(4-len(q["options"]))
        row = [q["id"], int(y), q["set"], q["pos"], q["skill"], codes.get(q["skill"], ""), q["diff"], SN[strand_of(q["skill"])], q["thinking"], q["fmt"], q["steps"], fix(q["text"]), q.get("diagram", "")]
        for v, l in opts: row += [v, l]
        row += [q["answer"], q.get("typed_wrong", ""), fix(q["expl"]), q.get("hint", ""), "Yes, from " + q["shared_from"] if q.get("shared_from") else "", "Test only (not used in practice)", "Reviewed by teacher (17 Dec 2026)"]
        ws.append(row)
for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79"); c.alignment = Alignment(wrap_text=True, vertical="top")
widths = [12, 6, 8, 8, 10, 18, 9, 18, 14, 14, 11, 60, 26] + [14, 26]*4 + [14, 30, 50, 24, 18, 18, 18]
for i, w in enumerate(widths): ws.column_dimensions[ws.cell(1, i+1).column_letter].width = w
for r in ws.iter_rows(min_row=2):
    for c in r: c.alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "E2"; ws.auto_filter.ref = ws.dimensions
s2 = wb.create_sheet("Test sets")
s2.append(["Year", "Set (node + version)", "Position", "Question id", "Difficulty", "Skill id", "Strand"])
for r in sets: s2.append([int(r[0]), r[1], r[2], r[3], r[4], r[5], SN[r[6]]])
s3 = wb.create_sheet("Summary")
s3.append(["Year", "Difficulty", "Needed", "In pool", "Number and algebra", "Measurement and space", "Statistics and probability"])
NEED = {"3": {1: 39, 2: 51, 3: 57, 4: 48, 5: 21}, "5": {1: 45, 2: 57, 3: 66, 4: 57, 5: 27}}
for y in "35":
    for L in range(1, 6):
        qs = [q for q in out[y] if q["diff"] == L]; c = collections.Counter(strand_of(q["skill"]) for q in qs)
        s3.append([int(y), L, NEED[y][L], len(qs), c["NA"], c["MG"], c["SP"]])
s4 = wb.create_sheet("Branching rules")
for r in [["After set", "Year 3 (out of 12)", "Year 5 (out of 14)"], ["A", "0-2 -> C then B; 3-7 -> B; 8-12 -> D", "0-2 -> C then B; 3-8 -> B; 9-14 -> D"], ["B", "0-5 -> C; 6-10 -> E; 11-12 -> F", "0-6 -> C; 7-12 -> E; 13-14 -> F"], ["D", "0-3 -> C; 4-8 -> E; 9-12 -> F", "0-4 -> C; 5-10 -> E; 11-14 -> F"], ["Note", "Each child gets one random version (1, 2 or 3) of each set.", "Starting values; adjust after trial."]]:
    s4.append(r)
for sh in (s2, s3, s4):
    for c in sh[1]: c.font = Font(bold=True)
wb.save('/mnt/project-files/question-bank/numeracy-y3-y5-batch2-test-sets.xlsx'); print("saved")
