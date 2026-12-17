"""Shared helpers for the literacy question banks (conventions, reading).

assemble(): puts questions into multistage test sets A..F x versions by difficulty,
mirroring the numeracy design, and leaves the rest as the practice pool.
write_xlsx(): writes the teacher review spreadsheet.
"""
import collections
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

STATUS = "Reviewed by teacher (17 Dec 2026)"

# Number of questions at difficulty 1..5 in each node, by set size (same as numeracy).
NODES = {
    12: {"A": [3, 4, 4, 1, 0], "B": [3, 5, 4, 0, 0], "C": [7, 5, 0, 0, 0],
         "D": [0, 0, 5, 6, 1], "E": [0, 3, 6, 3, 0], "F": [0, 0, 0, 6, 6]},
    14: {"A": [3, 5, 4, 2, 0], "B": [4, 5, 5, 0, 0], "C": [8, 6, 0, 0, 0],
         "D": [0, 0, 6, 6, 2], "E": [0, 3, 7, 4, 0], "F": [0, 0, 0, 7, 7]},
    16: {"A": [3, 5, 5, 3, 0], "B": [5, 6, 5, 0, 0], "C": [9, 7, 0, 0, 0],
         "D": [0, 0, 7, 7, 2], "E": [0, 3, 8, 5, 0], "F": [0, 0, 0, 8, 8]},
}
ORDER = "FDCABE"  # fill the sets that need rare difficulty levels first


def assemble(items, y, size, versions, R, prefix, split, v0=1, n0=0, q0=0):
    """items: dicts with d, sk and _kind. Returns (test, practice, sets).

    v0: number of the first version to make (versions v0 .. v0+versions-1); n0 / q0: last test /
    practice id number already used. A second batch of questions uses these to add new versions
    without changing the ids of the first batch."""
    nodes = NODES[size]
    need = size * 6 * versions
    if len(items) < need:
        raise SystemExit(f"Year {y}: only {len(items)} questions, need {need} for the test sets")
    pool = items[:]
    R.shuffle(pool)
    # keep a little of every skill for practice
    share = max(0.0, 1 - need / len(items))
    by_sk = collections.defaultdict(list)
    for q in pool:
        by_sk[q["sk"]].append(q)
    reserve = []
    for sk, qs in by_sk.items():
        k = min(len(qs) - 1, max(1, round(len(qs) * share))) if share > 0 else 0
        qs.sort(key=lambda q: q["d"])
        step = len(qs) / k if k else 0
        reserve += [qs[int(i * step)] for i in range(k)]
    rid = {id(q) for q in reserve}
    avail = [q for q in pool if id(q) not in rid]
    sets = {}
    used = set()
    for node in ORDER:
        for v in range(v0, v0 + versions):
            comp = nodes[node]
            levels = [L for L, c in enumerate(comp, 1) for _ in range(c)]
            want = {k: round(size * s) for k, s in split.items()}
            chosen = []
            for L in levels:
                kind = max(want, key=lambda k: want[k])
                q = pick(avail, used, L, kind, chosen) or pick(avail, used, L, None, chosen)
                if not q:
                    q = pick(reserve, used, L, kind, chosen) or pick(reserve, used, L, None, chosen)
                if not q:
                    raise SystemExit(f"Year {y}: ran out of questions for {node}{v}")
                used.add(id(q))
                want[q["_kind"]] = want.get(q["_kind"], 0) - 1
                chosen.append(q)
            # group by the first letter of the kind (e.g. all spelling, then all grammar and punctuation)
            groups = list(dict.fromkeys(k[0] for k in split))
            chosen.sort(key=lambda q: (groups.index(q["_kind"][0]), q["d"], R.random()))
            sets[f"{node}{v}"] = chosen
    test, n = [], n0
    out_sets = {}
    for node in "ABCDEF":
        for v in range(v0, v0 + versions):
            sid = f"{node}{v}"
            ids = []
            for q in sets[sid]:
                n += 1
                q["id"] = f"{prefix}-T-{n:04d}"
                q["pool"] = "test"
                ids.append(q["id"])
                test.append(q)
            out_sets[sid] = ids
    practice = [q for q in pool if id(q) not in used]
    practice.sort(key=lambda q: (q["sk"], q["d"]))
    for i, q in enumerate(practice, q0 + 1):
        q["id"] = f"{prefix}-Q-{i:04d}"
        q["pool"] = "practice"
    return test, practice, out_sets


def pick(cands, used, L, kind, chosen):
    have = collections.Counter(q["sk"] for q in chosen)
    for dist in (0, 1, -1, 2, -2):
        opts = [q for q in cands if id(q) not in used and q["d"] == L + dist and (kind is None or q["_kind"] == kind)]
        if opts:
            opts.sort(key=lambda q: have[q["sk"]])
            return opts[0]
    return None


def _style(ws, widths):
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E79")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate(widths):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions


def write_xlsx(bank, path, title):
    wb = Workbook()
    ws = wb.active
    ws.title = "Questions"
    where = {}
    for y, ss in bank["sets"].items():
        for sid, ids in ss.items():
            for pos, qid in enumerate(ids, 1):
                where.setdefault(qid, []).append(f"Y{y} {sid} #{pos}")
    hdr = ["Question id", "Year", "Pool", "Used in sets", "Skill id", "Skill", "Strand", "Difficulty (1-5)", "Format",
           "Passage id", "Question", "Sentence shown", "Read aloud (spelling)"]
    for L in "ABCD":
        hdr += [f"Option {L}", f"Mistake if {L}"]
    hdr += ["Correct answer", "Common wrong typed answers", "Explanation", "Hint", "Status", "Reviewer", "Review date", "Comments"]
    ws.append(hdr)
    sk = bank["skills"]
    for q in bank["questions"]:
        opts = (q.get("o") or []) + [["", ""]] * (4 - len(q.get("o") or []))
        row = [q["id"], q["y"], q["pool"], ", ".join(where.get(q["id"], [])), q["sk"], sk[q["sk"]]["name"],
               sk[q["sk"]]["strand"], q["d"], {"mc": "Pick one", "text": "Type a word", "multi": "Pick two or more",
                                              "order": "Put in order", "grid": "Table"}.get(q["fmt"], q["fmt"]),
               q.get("p", ""), q["t"], q.get("ln", ""), q.get("say", "")]
        for o in opts[:4]:
            row += [o[0], o[1]]
        if len(opts) > 4:
            row[-2] += " | more: " + "; ".join(o[0] for o in opts[4:])
        row += [q["a"], "; ".join(f"{a} ({b})" for a, b in q.get("tw", [])), q["ex"], q["h"], q["st"], "", "", ""]
        ws.append(row)
    _style(ws, [12, 6, 9, 16, 10, 30, 16, 9, 12, 10, 50, 50, 30] + [16, 24] * 4 + [16, 24, 50, 30, 18, 12, 12, 30])
    if bank.get("passages"):
        p = wb.create_sheet("Passages")
        p.append(["Passage id", "Year", "Title", "Text type", "Words", "Text", "Status", "Comments"])
        for pid, ps in bank["passages"].items():
            p.append([pid, ps["y"], ps["title"], ps["kind"], len(ps["body"].split()), ps["body"], STATUS, ""])
        _style(p, [10, 6, 30, 18, 8, 110, 18, 30])
    s = wb.create_sheet("Test sets")
    s.append(["Year", "Set", "Position", "Question id", "Difficulty", "Skill id", "Strand", "Passage id"])
    byid = {q["id"]: q for q in bank["questions"]}
    for y, ss in bank["sets"].items():
        for sid, ids in ss.items():
            for pos, qid in enumerate(ids, 1):
                q = byid[qid]
                s.append([int(y), sid, pos, qid, q["d"], q["sk"], sk[q["sk"]]["strand"], q.get("p", "")])
    _style(s, [6, 6, 8, 12, 9, 10, 22, 10])
    m = wb.create_sheet("Summary")
    m.append(["Year", "Skill id", "Skill", "Strand", "Test questions", "Practice questions", "Diff 1", "Diff 2",
              "Diff 3", "Diff 4", "Diff 5"])
    for k, v in sk.items():
        qs = [q for q in bank["questions"] if q["sk"] == k]
        d = collections.Counter(q["d"] for q in qs)
        m.append([int(k[1]), k, v["name"], v["strand"], sum(q["pool"] == "test" for q in qs),
                  sum(q["pool"] == "practice" for q in qs)] + [d.get(i, 0) for i in range(1, 6)])
    _style(m, [6, 10, 40, 22, 10, 10, 7, 7, 7, 7, 7])
    a = wb.create_sheet("About")
    for line in [
        f"ReadySet {title} question bank",
        "All questions and texts are original, written for ReadySet. None are copied from NAPLAN papers.",
        "Past NAPLAN answer keys were used only privately to match the mix of skills, difficulty and formats.",
        f"Status of every item: {STATUS}. Please check wording, answer, difficulty and the mistake labels.",
        "Write changes in the Comments column, or set Status to 'Reviewed by teacher' with your name and date.",
        "Tests: sets A..F, 2 versions each (A1..F2). Section 1 = A; then B or D, then C, E or F, as in NAPLAN Online.",
    ]:
        a.append([line])
    a.column_dimensions["A"].width = 120
    wb.save(path)
