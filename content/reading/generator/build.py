"""Build the Reading question bank from the source files.

Usage:  python3 -I build.py <out.json> <out.xlsx>

Source: ../source/reading-y*.txt (original ReadySet passages and questions).

Format
  @passage <n> | <title> | <text type> | <set>      set = A1..F2 for tests, P for practice
  paragraphs (blank line between them; "## " starts a subheading, "- " a bullet point)
  @q <skill> <difficulty> [mc|multi|order|grid|text] | <question>
     mc / multi:  "+ option" (correct) and "- option ~code" (wrong; code or label optional)
     order:       "1 item", "2 item" ... in the correct order; optional "slots a | b | c"
     grid:        "cols True | False" then "r statement | <column number from 0>"
     text:        "+ answer" (the word to type); "- wrong ~label" for common wrong answers
     "= explanation"
  @link <passage id from the year below> | <set>     reuse a passage (and its questions) as a link;
     any @q lines straight after it are extra questions for this year only
Each test set has two passages; each passage has SET_SIZE / 2 questions.
"""
import sys, os, re, json, random, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skills import SKILLS, STRANDS, HINTS, CODES  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))
from assemble import write_xlsx, STATUS  # noqa: E402

SRC = os.path.join(HERE, "..", "source")
YEARS = ["3", "5", "7", "9"]
SET_SIZE = {"3": 12, "5": 14, "7": 16, "9": 16}
R = random.Random(2027)


def parse(y, part=""):
    path = os.path.join(SRC, f"reading-y{y}{part}.txt")
    if not os.path.exists(path):
        return []
    blocks, cur, q = [], None, None
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        s = raw.rstrip("\n")
        if s.startswith("#") and not s.startswith("## "):
            continue
        where = f"reading-y{y}{part}.txt line {n}"
        if s.startswith("@passage") or s.startswith("@link"):
            kind = "passage" if s.startswith("@passage") else "link"
            head = [x.strip() for x in s.split(None, 1)[1].split("|")]
            cur = dict(kind=kind, head=head, body=[], qs=[], where=where)
            blocks.append(cur)
            q = None
        elif s.startswith("@q"):
            m = re.match(r"@q\s+(?:(mc|multi|order|grid|text)\s+)?([LITW]-\d\d)\s+(\d)\s*(\w+)?\s*\|\s*(.+)$", s)
            if not m:
                raise SystemExit(f"{where}: bad @q line")
            q = dict(sk=m.group(2), d=int(m.group(3)), fmt=m.group(1) or m.group(4) or "mc", t=m.group(5).strip(), opts=[],
                     order=[], rows=[], cols=[], slots=[], ex="", where=where)
            cur["qs"].append(q)
        elif q is None:
            if cur is None:
                if s.strip():
                    raise SystemExit(f"{where}: text before the first @passage")
                continue
            cur["body"].append(s)
        else:
            t = s.strip()
            if not t:
                continue
            if t[0] in "+-" and t[1:2] == " ":
                txt, _, lab = t[2:].partition("~")
                q["opts"].append([txt.strip(), t[0] == "+", lab.strip()])
            elif re.match(r"\d+ ", t):
                q["order"].append(t.split(" ", 1)[1].strip())
            elif t.startswith("cols "):
                q["cols"] = [x.strip() for x in t[5:].split("|")]
            elif t.startswith("slots "):
                q["slots"] = [x.strip() for x in t[6:].split("|")]
            elif t.startswith("r "):
                a, _, b = t[2:].rpartition("|")
                q["rows"].append([a.strip(), int(b)])
            elif t.startswith("= "):
                q["ex"] = t[2:].strip()
            else:
                raise SystemExit(f"{q['where']}: can't read line {n}: {t[:50]}")
    return blocks


def body_text(lines, poem=False):
    paras, buf = [], []
    for s in lines + [""]:
        if s.strip():
            buf.append(s.strip())
        elif buf:
            keep = poem or any(x.startswith(("- ", "## ")) for x in buf) or len(buf) <= 3 and all(len(x) < 40 for x in buf)
            paras.append("\n".join(buf) if keep else " ".join(buf))
            buf = []
    return "\n\n".join(paras)


def label(code, sk):
    if not code:
        return CODES["D"]
    return CODES.get(code, code)


def make_q(y, raw, pid, R=R):
    sk = f"R{y}-{raw['sk']}"
    if sk not in SKILLS:
        raise SystemExit(f"{raw['where']}: unknown skill {sk}")
    q = dict(y=int(y), sk=sk, d=raw["d"], fmt=raw["fmt"], t=raw["t"], dg="", o=[], a="", tw=[], ex=raw["ex"],
             h=HINTS[sk], p=pid, th=SKILLS[sk]["strand"])
    f = raw["fmt"]
    if not raw["ex"]:
        raise SystemExit(f"{raw['where']}: missing explanation (= line)")
    if f in ("mc", "multi"):
        right = [o[0] for o in raw["opts"] if o[1]]
        if len(raw["opts"]) < 3 or (f == "mc" and len(right) != 1) or (f == "multi" and len(right) < 2):
            raise SystemExit(f"{raw['where']}: check the options")
        opts = [[o[0], "" if o[1] else label(o[2], sk)] for o in raw["opts"]]
        if len({o[0] for o in opts}) != len(opts):
            raise SystemExit(f"{raw['where']}: repeated option")
        R.shuffle(opts)
        q["o"] = opts
        q["a"] = "|".join(o[0] for o in opts if o[0] in right) if f == "multi" else right[0]
    elif f == "order":
        if len(raw["order"]) < 3:
            raise SystemExit(f"{raw['where']}: order needs 3+ items")
        cards = [[x, ""] for x in raw["order"]]
        R.shuffle(cards)
        q["o"] = cards
        q["a"] = "|".join(raw["order"])
        q["slots"] = raw["slots"] or ["1st", "2nd", "3rd", "4th", "5th", "6th"][: len(raw["order"])]
    elif f == "grid":
        if not raw["cols"] or len(raw["rows"]) < 2:
            raise SystemExit(f"{raw['where']}: grid needs cols and rows")
        q["rows"] = [r[0] for r in raw["rows"]]
        q["cols"] = raw["cols"]
        q["a"] = "|".join(str(r[1]) for r in raw["rows"])
    elif f == "text":
        right = [o[0] for o in raw["opts"] if o[1]]
        if len(right) != 1:
            raise SystemExit(f"{raw['where']}: text needs one + answer")
        q["a"] = right[0]
        q["tw"] = [[o[0], label(o[2], sk)] for o in raw["opts"] if not o[1]]
    else:
        raise SystemExit(f"{raw['where']}: unknown format {f}")
    return q


def main(out_json, out_xlsx):
    passages, questions, sets = {}, [], {}
    by_pid = {}  # passage id -> its questions (for links)
    for y in YEARS:
        # batch 1 (reading-y3.txt ...) keeps its own random order, so its ids and options never change;
        # batch 2 (reading-y3-b.txt ...) adds sets A3..F6 and more practice passages.
        R2 = random.Random(4000 + int(y))
        blocks = [(b, R) for b in parse(y)] + [(b, R2) for b in parse(y, "-b")]
        if not blocks:
            continue
        per = SET_SIZE[y] // 2
        ysets = collections.defaultdict(list)
        practice = []
        for b, rng in blocks:
            if b["kind"] == "passage":
                if len(b["head"]) != 4:
                    raise SystemExit(f"{b['where']}: @passage needs 4 parts")
                num, title, kind, setid = b["head"]
                pid = f"R{y}-P{int(num):02d}"
                if pid in passages:
                    raise SystemExit(f"{b['where']}: duplicate passage {pid}")
                passages[pid] = dict(id=pid, y=int(y), title=title, kind=kind, body=body_text(b["body"], "poem" in kind.lower()))
                qs = [make_q(y, r, pid, rng) for r in b["qs"]]
                by_pid[pid] = qs
            else:
                src, setid = b["head"]
                if src not in by_pid:
                    raise SystemExit(f"{b['where']}: unknown passage {src}")
                pid = src
                qs = []
                for old in by_pid[src]:
                    q = dict(old)
                    q["y"] = int(y)
                    q["sk"] = f"R{y}-" + old["sk"].split("-", 1)[1]
                    q["h"] = HINTS[q["sk"]]
                    q["d"] = max(1, old["d"] - 3)
                    q["link"] = old["sk"]
                    qs.append(q)
                qs += [make_q(y, r, pid, rng) for r in b["qs"]]
            if setid != "P" and len(qs) != per:
                raise SystemExit(f"{b['where']}: {len(qs)} questions, a Year {y} test passage needs {per}")
            if setid == "P":
                practice += qs
            else:
                ysets[setid].append(qs)
        n = 0
        out_sets = {}
        for vs in ((1, 2), (3, 4), (5, 6)):  # versions 1-2 first, so their ids never change
          for node in "ABCDEF":
            for v in vs:
                sid = f"{node}{v}"
                if sid not in ysets:
                    continue
                if len(ysets[sid]) != 2:
                    raise SystemExit(f"Year {y} set {sid}: {len(ysets[sid])} passages, need 2")
                ids = []
                for qs in sorted(ysets[sid], key=lambda qs: sum(q["d"] for q in qs)):
                    for q in qs:
                        n += 1
                        q["id"] = f"R{y}-T-{n:04d}"
                        q["pool"] = "test"
                        ids.append(q["id"])
                        questions.append(q)
                out_sets[sid] = ids
        out_sets = dict(sorted(out_sets.items(), key=lambda kv: (kv[0][0], int(kv[0][1:]))))
        for i, q in enumerate(practice, 1):
            q["id"] = f"R{y}-Q-{i:04d}"
            q["pool"] = "practice"
            questions.append(q)
        missing = [f"{nd}{v}" for nd in "ABCDEF" for v in (1, 2) if f"{nd}{v}" not in out_sets]
        sets[y] = out_sets
        avg = {s: round(sum(q["d"] for q in questions if q["id"] in ids) / len(ids), 1) for s, ids in out_sets.items()}
        print(f"Year {y}: {len(out_sets)} sets, {sum(len(v) for v in out_sets.values())} test questions, "
              f"{len(practice)} practice. Missing sets: {missing or 'none'}. Avg difficulty {avg}")
    for q in questions:
        q["st"] = STATUS
    bank = dict(domain="reading", strands=STRANDS,
                skills={k: v for k, v in SKILLS.items() if any(q["sk"] == k for q in questions)},
                questions=questions, sets=sets, passages=passages)
    json.dump(bank, open(out_json, "w"), ensure_ascii=False, separators=(",", ":"))
    write_xlsx(bank, out_xlsx, "Reading")
    print("wrote", out_json, len(questions), "questions,", len(passages), "passages")


if __name__ == "__main__":
    main(*sys.argv[1:3])
