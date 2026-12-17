"""Add test versions 4, 5 and 6 (and extra practice questions) to every Numeracy year.

Usage:  python3 -I add_versions.py <numeracy.json> <out.xlsx>

Versions 1-3 and their question ids stay exactly as they are, so children's past results
still line up. New questions come from the same templates as the first batch (gen.py and
gen2.py for Years 3 and 5, gen79.py for Years 7 and 9) with new seeds; anything already in
the bank (same text, answer and options) is skipped. New test ids carry on from the last
one (Y3-T-0217 ...), new practice ids from the last practice id. Every new question is
marked "Reviewed by teacher (17 Dec 2026)" and listed in the review spreadsheet.
Running it twice does nothing the second time (it stops if version 4 already exists).
"""
import sys, os, re, json, random, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

NEW_FORMS = (4, 5, 6)
STATUS = "Reviewed by teacher (17 Dec 2026)"
NODES35 = {"3": {"A": [3, 4, 4, 1, 0], "B": [3, 5, 4, 0, 0], "D": [0, 0, 5, 6, 1], "C": [7, 5, 0, 0, 0], "E": [0, 3, 6, 3, 0], "F": [0, 0, 0, 6, 6]},
           "5": {"A": [3, 5, 4, 2, 0], "B": [4, 5, 5, 0, 0], "D": [0, 0, 6, 6, 2], "C": [8, 6, 0, 0, 0], "E": [0, 3, 7, 4, 0], "F": [0, 0, 0, 7, 7]}}
SPLIT = {"NA": .55, "MG": .30, "SP": .15}
EXTRA_PRACTICE_PER_SKILL = 4


def strand_of(skill):
    s = skill.split("-")[1][0]
    return "NA" if s in "NA" else "MG" if s in "MS" else "SP"


def key(t, a, o):
    return t + "|" + a + "|" + ",".join(sorted(x[0] for x in o))


def fix(t):
    t = re.sub(r"\b([Aa]) ([aeiouAEIOU])", lambda m: m.group(1) + "n " + m.group(2), t)
    return re.sub(r"\b1 paw pictures", "1 paw picture", t)


def thinking(q):
    """Same rule as the first Year 3/5 batch (build2.py)."""
    sk = q["skill"][3:]; t = q["text"]
    if q["steps"] == "Multi-step": return "Problem-solving"
    if sk in ("A-01", "A-03", "A-04", "S-04", "P-02") or q["diff"] == 5 or t.startswith(("Which list", "When you add", "A normal dice", "Bag A")): return "Reasoning"
    if re.match(r"^[\d□$]", t) or t.startswith(("Round", "What is half", "Which number is the largest", "What is ", "Which decimal", "Which fraction")) and q["diff"] <= 3: return "Fluency"
    if q["diff"] <= 2 and sk in ("N-04", "N-05", "N-06", "N-07", "N-08", "N-10", "N-12", "N-11", "A-01", "A-02", "A-04", "A-05", "N-01", "N-02", "M-04", "N-15"): return "Fluency"
    return "Understanding"


def parse_tw(s):
    out = []
    for part in (s or "").split("; "):
        m = re.match(r"(.+?) \((.+)\)$", part.strip())
        if m and m.group(1) != "":
            out.append([m.group(1), m.group(2)])
    return out


def to_site(q, y):
    """Old Year 3/5 template output -> bank question."""
    typed = q["fmt"] == "Typed answer"
    a = q["answer"].replace(" °", "°")
    o = [] if typed else [[v.replace(" °", "°"), l] for v, l in q["options"]]
    return dict(y=int(y), sk=q["skill"], d=q["diff"], th=thinking(q), fmt="typed" if typed else "mc", t=fix(q["text"]),
                dg=q.get("diagram", ""), o=o, a=a, tw=parse_tw(q.get("typed_wrong")) if typed else [], ex=fix(q["expl"]),
                h=q.get("hint", ""), steps=q.get("steps", ""))


def valid35(q):
    if not q or not q.get("text"): return False
    if q["fmt"] == "Multiple choice":
        vals = [o[0] for o in q["options"]]
        if len(vals) != 4 or len(set(vals)) != 4 or vals.count(q["answer"]) != 1: return False
        if any(not l for v, l in q["options"] if v != q["answer"]): return False
        if any(v.startswith("-") or v.startswith("$-") for v in vals): return False
    return True


def drawable(s):
    """Only keep questions whose picture diagrams.py can draw."""
    if not s["dg"]:
        return True
    import diagrams
    try:
        diagrams.route(dict(s, id="check"))
        return True
    except Exception:
        return False


def harvest35(y, used, per_fn=60):
    import gen, gen2
    from gen2 import Y3TO5
    gen.R.seed(4100 + int(y)); gen2.R.seed(4200 + int(y))
    fns = [f for f, _ in (gen.Y3 if y == "3" else gen.Y5)] + [f for f, _ in (gen2.H3 if y == "3" else gen2.H5)]
    out, seen = [], set(used)
    for fn in fns:
        for _ in range(per_fn):
            try:
                q = fn()
            except Exception:
                continue
            if not valid35(q): continue
            s = to_site(q, y)
            k = key(s["t"], s["a"], s["o"])
            if k in seen: continue
            if not drawable(s): continue
            seen.add(k); s["tpl"] = fn.__name__; out.append(s)
    if y == "5":
        # Year 3 questions also feed the easy end of Year 5 (as in the first batch, about 1 in 5)
        gen.R.seed(4300); gen2.R.seed(4400)
        for fn in [f for f, _ in gen.Y3] + [f for f, _ in gen2.H3]:
            for _ in range(8):
                try:
                    q = fn()
                except Exception:
                    continue
                if not valid35(q) or q["diff"] > 4: continue
                s = to_site(q, "5")
                s["sk"] = "Y5-" + Y3TO5[q["skill"][3:]]; s["d"] = max(1, q["diff"] - 2); s["tpl"] = "y3:" + fn.__name__
                k = key(s["t"], s["a"], s["o"])
                if k in seen: continue
                if not drawable(s): continue
                seen.add(k); out.append(s)
    return out


def assemble35(y, C, R):
    """Three new forms of each node, same method as the first batch (build2.py)."""
    nodes = NODES35[y]
    slots = collections.defaultdict(list)
    for node, comp in nodes.items():
        for f in NEW_FORMS:
            for L, c in enumerate(comp, 1):
                slots[L] += [(node, f)] * c
    bylevel = collections.defaultdict(list)
    for q in C: bylevel[q["d"]].append(q)
    assign = collections.defaultdict(list); used = set()
    for L, sl in sorted(slots.items()):
        groups = collections.defaultdict(list)
        for q in bylevel[L]: groups[strand_of(q["sk"])].append(q)
        for g in groups.values(): R.shuffle(g)
        inter = []
        while any(groups.values()) and len(inter) < len(sl) * 2:
            for s in ("NA", "MG", "NA", "SP", "NA", "MG"):
                if groups[s]: inter.append(groups[s].pop())
        if len(inter) < len(sl):
            raise SystemExit(f"Year {y}: only {len(inter)} new questions at difficulty {L}, need {len(sl)}")
        uniq = sorted(set(sl)); R.shuffle(uniq)
        need = collections.Counter(sl); order = []
        while len(order) < len(sl):
            for u in uniq:
                if need[u] > 0: order.append(u); need[u] -= 1
        for u, q in zip(order, inter):
            assign[u].append(q); used.add(id(q))
    spare = [q for q in C if id(q) not in used]

    def cost(lst):
        c = collections.Counter(strand_of(q["sk"]) for q in lst); n = len(lst)
        sk = collections.Counter(q["sk"] for q in lst)
        tp = collections.Counter(q["tpl"] for q in lst)
        return (sum((c[k] - n * p) ** 2 for k, p in SPLIT.items()) + 3 * sum(v - 1 for v in sk.values() if v > 1)
                + 2 * sum(v - 1 for v in tp.values() if v > 1))
    keys = list(assign)
    for _ in range(80000):
        a = R.choice(keys)
        ia = R.randrange(len(assign[a])); qa = assign[a][ia]
        if R.random() < .3:  # swap in a spare question of the same difficulty
            cands = [q for q in spare if q["d"] == qa["d"]]
            if not cands: continue
            qb = R.choice(cands)
            before = cost(assign[a]); assign[a][ia] = qb
            if cost(assign[a]) > before: assign[a][ia] = qa
            else: spare.remove(qb); spare.append(qa)
            continue
        b = R.choice(keys)
        if a == b: continue
        ib = R.randrange(len(assign[b])); qb = assign[b][ib]
        if qa["d"] != qb["d"]: continue
        before = cost(assign[a]) + cost(assign[b])
        assign[a][ia], assign[b][ib] = qb, qa
        if cost(assign[a]) + cost(assign[b]) > before: assign[a][ia], assign[b][ib] = qa, qb
    return assign, spare


def typed_share(qs, R, share=.2):
    have = sum(q["fmt"] == "typed" for q in qs)
    conv = [q for q in qs if q["fmt"] == "mc" and q["d"] >= 2 and re.fullmatch(r"\$?\d+(\.\d\d)?( ?[a-zA-Z²°]+)?", q["a"])]
    R.shuffle(conv)
    for q in conv[:max(0, round(share * len(qs)) - have)]:
        q["tw"] = [[v, l] for v, l in q["o"] if v != q["a"]]; q["o"] = []; q["fmt"] = "typed"


def extra_practice(spare, skills, have):
    bysk = collections.defaultdict(list)
    for q in spare: bysk[q["sk"]].append(q)
    out = []
    for sk in skills:
        lst = sorted(bysk.get(sk, []), key=lambda q: q["d"])
        k = EXTRA_PRACTICE_PER_SKILL + max(0, 6 - have.get(sk, 0))
        pick = []
        while len(pick) < k and lst:
            # spread over difficulty levels and templates
            lst.sort(key=lambda q: (sum(p["d"] == q["d"] for p in pick), sum(p["tpl"] == q["tpl"] for p in pick)))
            pick.append(lst.pop(0))
        out += pick
    return out


def next_num(qs, prefix):
    nums = [int(q["id"].rsplit("-", 1)[1]) for q in qs if q["id"].startswith(prefix)]
    return max(nums, default=0)


def year35(bank, y, R):
    old = [q for q in bank["questions"] if str(q["y"]) == y]
    used = {key(q["t"], q["a"], q["o"] or [[v, ""] for v, _ in q.get("tw", [])]) for q in old} | {key(q["t"], q["a"], q["o"]) for q in old}
    C = harvest35(y, used)
    print(f"Year {y}: {len(C)} new candidate questions", dict(sorted(collections.Counter(q['d'] for q in C).items())))
    assign, spare = assemble35(y, C, R)
    tests = [q for v in assign.values() for q in v]
    typed_share(tests, R)
    have = collections.Counter(q["sk"] for q in old if q["pool"] == "practice")
    practice = extra_practice(spare, [k for k in bank["skills"] if k.startswith(f"Y{y}-")], have)
    return assign, practice


def year79(bank, y):
    import build79 as B
    import gen79 as G
    old = [q for q in bank["questions"] if str(q["y"]) == y]
    used = {key(q["t"], q["a"], q["o"]) for q in old}
    R = random.Random(9100 + int(y)); G.R.seed(9300 + int(y))
    # build79 makes 3 forms and its own practice pool; we keep only questions not already in the bank
    orig_candidates = B.candidates

    def fresh(cfg, tries=70):
        return [q for q in orig_candidates(cfg, tries) if key(q["t"], q["a"], q["o"]) not in used]
    B.candidates = fresh
    try:
        practice, tests, sets = B.build_year(y, B.YEARS[y], R)
    finally:
        B.candidates = orig_candidates
    byid = {q["id"]: q for q in tests}
    assign = {}
    for s, ids in sets.items():
        node, f = s[0], int(s[1:])
        assign[(node, f + 3)] = [byid[i] for i in ids]
    have = collections.Counter(q["sk"] for q in old if q["pool"] == "practice")
    # build79 picks 6 per skill; keep the first EXTRA_PRACTICE_PER_SKILL (+ top-up for thin skills)
    bysk = collections.defaultdict(list)
    for q in practice: bysk[q["sk"]].append(q)
    keep = []
    for sk, lst in bysk.items():
        keep += lst[:EXTRA_PRACTICE_PER_SKILL + max(0, 6 - have.get(sk, 0))]
    return assign, keep, B.to_bank


def main(bank_path, xlsx_path):
    bank = json.load(open(bank_path))
    if any("A4" in s for s in bank["sets"].values()):
        raise SystemExit("versions 4-6 already exist; nothing to do")
    new_rows = []
    for y in ("3", "5", "7", "9"):
        if y in "35":
            assign, practice = year35(bank, y, random.Random(5100 + int(y)))
            conv = None
        else:
            assign, practice, conv = year79(bank, y)
        old = [q for q in bank["questions"] if str(q["y"]) == y]
        nt, nq = next_num(old, f"Y{y}-T-"), next_num(old, f"Y{y}-Q-")
        out = []
        for (node, f) in sorted(assign, key=lambda x: ("ABDCEF".index(x[0]), x[1])):
            qs = assign[(node, f)]
            if y in "35":
                qs = sorted(qs, key=lambda q: (q["d"], q["t"]))
            ids = []
            for q in qs:
                nt += 1; q["id"] = f"Y{y}-T-{nt:04d}"; q["pool"] = "test"; q["set"] = f"{node}{f}"
                ids.append(q["id"]); out.append(q)
            bank["sets"][y][f"{node}{f}"] = ids
        for q in sorted(practice, key=lambda q: (q["sk"], q["d"])):
            nq += 1; q["id"] = f"Y{y}-Q-{nq:04d}"; q["pool"] = "practice"; q["set"] = ""
            out.append(q)
        for q in out:
            if conv:
                b = conv(q, y); b["st"] = STATUS
            else:
                b = {k: q[k] for k in ("id", "y", "sk", "d", "th", "fmt", "t", "dg", "o", "a", "tw", "ex", "h", "pool")}
                b["st"] = STATUS
            bank["questions"].append(b)
            new_rows.append((b, q.get("set", "")))
        # keep sets in A1..A6, B1..B6 order
        bank["sets"][y] = dict(sorted(bank["sets"][y].items(), key=lambda kv: ("ABCDEF".index(kv[0][0]), int(kv[0][1:]))))
        tests = [b for b, s in new_rows if b["y"] == int(y) and b["pool"] == "test"]
        prac = [b for b, s in new_rows if b["y"] == int(y) and b["pool"] == "practice"]
        st = collections.Counter(strand_of(b["sk"]) for b in tests)
        print(f"  Year {y}: +{len(tests)} test (versions 4-6), +{len(prac)} practice; strands",
              {k: f"{v / len(tests):.0%}" for k, v in st.items()}, "typed", f"{sum(b['fmt'] == 'typed' for b in tests) / len(tests):.0%}")
    # pictures for new Year 3/5 questions
    import diagrams
    drawn = 0
    for b, _ in new_rows:
        if b["dg"] and b["y"] in (3, 5):
            b["svg"] = diagrams.route(b); drawn += 1
    print("pictures drawn", drawn)
    json.dump(bank, open(bank_path, "w"), separators=(",", ":"), ensure_ascii=False)
    write_xlsx(xlsx_path, bank, new_rows)


def write_xlsx(path, bank, rows):
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    FMT = {"mc": "Multiple choice", "typed": "Typed answer", "multi": "Select all that apply", "order": "Put in order"}
    SN = {"NA": "Number and algebra", "MG": "Measurement and space", "SP": "Statistics and probability"}
    wb = Workbook(); ws = wb.active; ws.title = "New questions"
    hdr = ["Question id", "Year", "Pool", "Test set", "Skill id", "Skill", "Difficulty (1-5)", "Strand", "Thinking type", "Format", "Question text", "Picture",
           "Option A", "Mistake if A", "Option B", "Mistake if B", "Option C", "Mistake if C", "Option D", "Mistake if D", "More options",
           "Correct answer", "Common typed wrong answers", "Worked explanation", "Hint", "Status", "Reviewer", "Review date", "Teacher comment"]
    ws.append(hdr)
    for b, s in rows:
        opts = [list(o) for o in b["o"]]
        four = opts[:4] + [["", ""]] * (4 - len(opts[:4])) if b["fmt"] == "mc" else [["", ""]] * 4
        more = " | ".join(o[0] for o in opts) if b["fmt"] in ("multi", "order") else ""
        row = [b["id"], b["y"], "Test" if b["pool"] == "test" else "Practice", s, b["sk"], bank["skills"].get(b["sk"], {}).get("name", ""), b["d"],
               SN[strand_of(b["sk"])], b.get("th", ""), FMT.get(b["fmt"], b["fmt"]), b["t"], b["dg"] + (" (drawn)" if b.get("svg") else "")]
        for v, l in four: row += [v, l]
        row += [more, b["a"], "; ".join(f"{v} ({l})" for v, l in b["tw"]), b["ex"], b["h"], b["st"], "", "", ""]
        ws.append(row)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79"); c.alignment = Alignment(wrap_text=True, vertical="top")
    widths = [12, 6, 9, 8, 10, 30, 9, 18, 14, 14, 60, 22] + [14, 26] * 4 + [20, 16, 30, 50, 24, 22, 16, 12, 30]
    for i, w in enumerate(widths): ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
    for r in ws.iter_rows(min_row=2):
        for c in r: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "E2"; ws.auto_filter.ref = ws.dimensions
    s2 = wb.create_sheet("Summary")
    s2.append(["Year", "Test versions now", "New test questions", "New practice questions", "Practice questions in total"])
    for y in "3579":
        s2.append([int(y), len(bank["sets"][y]) // 6, sum(b["y"] == int(y) and b["pool"] == "test" for b, _ in rows),
                   sum(b["y"] == int(y) and b["pool"] == "practice" for b, _ in rows),
                   sum(q["y"] == int(y) and q["pool"] == "practice" for q in bank["questions"])])
    for c in s2[1]: c.font = Font(bold=True)
    wb.save(path); print("saved", path)


if __name__ == "__main__":
    main(*sys.argv[1:3])
