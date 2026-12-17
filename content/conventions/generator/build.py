"""Build the Language Conventions question bank from the source files.

Usage:  python3 -I build.py <out.json> <out.xlsx>

Reads ../source/spelling-y*.txt and ../source/gp-y*.txt (original ReadySet items),
turns them into questions, assembles test sets A1..F6 per year (batch 1 = A1..F2 from spelling-y3.txt etc.,
batch 2 = A3..F6 from spelling-y3-b.txt etc.) and puts the rest
in the practice pool. Output JSON has the same shape as public/data/numeracy.json.
"""
import sys, os, re, json, random, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skills import SKILLS, STRANDS, HINTS, LABELS  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))
from assemble import assemble, write_xlsx, STATUS  # noqa: E402

SRC = os.path.join(HERE, "..", "source")
YEARS = ["3", "5", "7", "9"]
VERSIONS = 2   # batch 1: sets A1..F2
VERSIONS2 = 4  # batch 2: sets A3..F6
SET_SIZE = {"3": 12, "5": 14, "7": 16, "9": 16}
R = random.Random(2027)


def lines(path):
    if not os.path.exists(path):
        return []
    out = []
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        s = raw.rstrip("\n")
        if not s.strip() or s.lstrip().startswith("#"):
            continue
        out.append((n, s))
    return out


# ---------- spelling ----------
VOW = "aeiou"
# Real English words are never used as "misspellings" (word lists from the wbritish/wamerican packages, if installed).
REAL = set()
for _f in ("/usr/share/dict/british-english-large", "/usr/share/dict/american-english-large", "/usr/share/dict/words"):
    if os.path.exists(_f):
        REAL |= {x.strip().lower() for x in open(_f, encoding="utf-8", errors="ignore")}


def misspellings(w):
    """Plausible wrong spellings of w, made by common error patterns."""
    c = set()
    lw = w
    for i in range(1, len(lw) - 1):
        a = lw[i]
        if a.isalpha() and a not in VOW and lw[i - 1] in VOW and lw[i + 1] in VOW + "l":
            c.add(lw[:i] + a + lw[i:])  # double a single consonant
        if a == lw[i + 1] and a not in VOW:
            c.add(lw[:i] + lw[i + 1:])  # drop a double
    pairs = [("ie", "ei"), ("ei", "ie"), ("ea", "ee"), ("ee", "ea"), ("ou", "ow"), ("ai", "ay"), ("ay", "ai"),
             ("oa", "o"), ("ck", "k"), ("ph", "f"), ("tion", "sion"), ("sion", "tion"), ("cian", "tion"),
             ("le", "el"), ("el", "le"), ("ous", "us"), ("ible", "able"), ("able", "ible"), ("ance", "ence"),
             ("ence", "ance"), ("ant", "ent"), ("ent", "ant"), ("ary", "ery"), ("ery", "ary"), ("c", "s"),
             ("y", "ey"), ("igh", "ie"), ("ture", "cher"), ("er", "ur"), ("or", "er"), ("our", "or"),
             ("ch", "tch"), ("tch", "ch"), ("dge", "ge"), ("wh", "w"), ("kn", "n"), ("wr", "r"), ("mb", "m"),
             ("gu", "g"), ("qu", "kw"), ("x", "cks"), ("ies", "ys"), ("ied", "yed"), ("ful", "full"), ("ly", "ley")]
    for a, b in pairs:
        i = lw.find(a, 1 if a in ("c", "s", "y") else 0)
        if i >= 0:
            c.add(lw[:i] + b + lw[i + len(a):])
    if lw.endswith("e"):
        c.add(lw[:-1])
    if len(lw) >= 7:
        for i in range(3, len(lw) - 2):
            if lw[i] in VOW and lw[i - 1] not in VOW and lw[i + 1] not in VOW and lw[i - 2] in VOW:
                c.add(lw[:i] + lw[i + 1:])  # drop an unstressed vowel
    c.discard(w)
    prim = sorted(x for x in c if len(x) >= 3 and x != w and x not in REAL)
    misspellings.last_prim = prim
    if len(prim) >= 3:
        return prim
    f = set()  # simpler slips, only when the patterns above found too few
    swap = {"a": ["e", "u"], "e": ["i", "a"], "i": ["e", "y", "ee"], "o": ["u"], "u": ["o", "a"]}
    for i in range(1, len(lw)):
        for b in swap.get(lw[i], []):
            f.add(lw[:i] + b + lw[i + 1:])
    if lw[-1] not in VOW + "y":
        f.add(lw + "e")
        f.add(lw + lw[-1])
    return prim + sorted(x for x in f if x != w and x not in REAL and x not in prim)


def spelling_items(y, part=""):
    out = []
    for n, s in lines(os.path.join(SRC, f"spelling-y{y}{part}.txt")):
        p = [x.strip() for x in s.split("|")]
        if len(p) != 5:
            raise SystemExit(f"spelling-y{y}.txt line {n}: expected 5 fields, got {len(p)}")
        w, d, sk, miss, sent = p
        if sent.count("_") != 1:
            raise SystemExit(f"spelling-y{y}.txt line {n}: sentence needs exactly one _")
        if miss == w:
            raise SystemExit(f"spelling-y{y}.txt line {n}: misspelling equals the word")
        out.append(dict(w=w, d=int(d), sk=f"C{y}-{sk}", miss=miss, sent=sent, line=n))
    seen = set()
    for it in out:
        if it["w"].lower() in seen:
            raise SystemExit(f"spelling-y{y}: duplicate word {it['w']}")
        seen.add(it["w"].lower())
    return out


def cap(sent, word):
    """A word at the start of the sentence gets a capital letter."""
    return word[:1].upper() + word[1:] if sent.startswith("_") else word


def spell_q(y, it, kind, R=R):
    w, sent, sk = it["w"], it["sent"], it["sk"]
    lab = LABELS.get(sk, "spelling pattern not known yet")
    blank = sent.replace("_", "_____")
    full = sent.replace("_", w)
    q = dict(y=int(y), sk=sk, d=it["d"], dg="", tw=[[it["miss"], lab]], h=HINTS[sk], ex="", o=[], a=w)
    if kind == "dictate":
        q.update(fmt="text", t="Listen to the word, then type it in the box.", ln=blank,
                 say=f"{w}. {full} {w}.", ex=f'The word is spelt "{w}". {HINTS[sk]}', th="Spelling: write")
    elif kind == "proof":
        # NAPLAN paper and online style: the misspelt word is circled (here: highlighted)
        q.update(fmt="text", t="The spelling mistake in this sentence has been highlighted. Type the correct spelling.",
                 ln=sent.replace("_", f"**{cap(sent, it['miss'])}**"),
                 ex=f'"{it["miss"]}" should be spelt "{w}". {HINTS[sk]}', th="Spelling: proofread")
    elif kind == "find":
        # the mistake is not marked: the child has to find it, then fix it
        q.update(fmt="text", t="There is one spelling mistake in this sentence. Type the correct spelling of the word.",
                 ln=sent.replace("_", cap(sent, it["miss"])),
                 ex=f'"{it["miss"]}" should be spelt "{w}". {HINTS[sk]}', th="Spelling: find and fix")
    elif kind == "spot":
        # "Shade the bubble under the spelling mistake": tap the misspelt word
        toks = sent.replace("_", "\x00").split()
        at = next(i for i, t in enumerate(toks) if "\x00" in t)
        toks = [t.replace("\x00", cap(sent, it["miss"])) for t in toks]
        cands = [i for i, t in enumerate(toks) if i != at and len(re.sub(r"[^A-Za-z]", "", t)) >= 3]
        if len(cands) < 3:
            cands = [i for i in range(len(toks)) if i != at]
        R.shuffle(cands)
        keys = sorted(cands[:3] + [at])
        q.update(fmt="pick", t="There is one spelling mistake in this sentence. Tap the bubble under the spelling mistake.",
                 ln=" ".join(toks), o=[[f"w{i}", "" if i == at else "picked a word that is spelt correctly"] for i in keys],
                 a=f"w{at}", tw=[], ex=f'"{it["miss"]}" is the mistake. It should be spelt "{w}". {HINTS[sk]}',
                 th="Spelling: find")
    else:
        ms = [m for m in misspellings(w.lower()) if m != it["miss"].lower()]
        npat = len(misspellings.last_prim) if hasattr(misspellings, "last_prim") else len(ms)
        head = ms[:npat]
        R.shuffle(head)
        extra = head + ms[npat:]
        if len(extra) < 2:
            raise SystemExit(f"not enough misspellings for {w}")
        if w[0].isupper():
            extra = [m.capitalize() for m in extra]
        opts = [[w, ""], [it["miss"], lab], [extra[0], lab], [extra[1], lab]]
        R.shuffle(opts)
        q.update(fmt="mc", t="Which word correctly completes the sentence?", ln=blank, o=opts,
                 ex=f'The correct spelling is "{w}". {HINTS[sk]}', th="Spelling: recognise")
    return q


# ---------- grammar and punctuation ----------
def gp_items(y, part="", R=R):
    out = []
    for n, s in lines(os.path.join(SRC, f"gp-y{y}{part}.txt")):
        p = [x.strip() for x in s.split("|")]
        if len(p) != 9:
            raise SystemExit(f"gp-y{y}.txt line {n}: expected 9 fields, got {len(p)}: {s[:60]}")
        sk, d, t, ln, a, w1, w2, w3, ex = p
        sk = f"C{y}-{sk}"
        if sk not in SKILLS:
            raise SystemExit(f"gp-y{y}.txt line {n}: unknown skill {sk}")
        default = LABELS.get(sk, "")
        opts = [[a, ""]]
        for w in (w1, w2, w3):
            txt, _, lab = w.partition("~")
            opts.append([txt.strip(), lab.strip() or default])
        if len({o[0] for o in opts}) != 4:
            raise SystemExit(f"gp-y{y}.txt line {n}: repeated option")
        R.shuffle(opts)
        th = "Punctuation" if "-P-" in sk else "Grammar"
        out.append(dict(y=int(y), sk=sk, d=int(d), fmt="mc", t=t, ln=ln, dg="", o=opts, a=a, tw=[],
                        ex=ex, h=HINTS[sk], th=th, line=n))
    return out


def pick_items(y, part=""):
    """"Tap the place" questions: tap the word that needs fixing or the gap where a mark goes."""
    out = []
    for n, s in lines(os.path.join(SRC, f"pick-y{y}{part}.txt")):
        p = [x.strip() for x in s.split("|")]
        if len(p) != 5:
            raise SystemExit(f"pick-y{y}.txt line {n}: expected 5 fields, got {len(p)}")
        sk, d, t, marked, ex = p
        sk = f"C{y}-{sk}"
        if sk not in SKILLS:
            raise SystemExit(f"pick-y{y}.txt line {n}: unknown skill {sk}")
        toks, opts, ans = [], [], None
        for i, tok in enumerate(marked.split()):
            key = None
            if tok[0] in "*+":
                key, right, tok = f"w{i}", tok[0] == "*", tok[1:]
            elif tok[-1] in "^~":
                key, right, tok = f"g{i}", tok[-1] == "^", tok[:-1]
            toks.append(tok)
            if key:
                opts.append([key, "" if right else LABELS[sk]])
                if right:
                    if ans:
                        raise SystemExit(f"pick-y{y}.txt line {n}: more than one right answer")
                    ans = key
        if not ans or len(opts) != 4:
            raise SystemExit(f"pick-y{y}.txt line {n}: needs one right place and four bubbles, got {len(opts)}")
        th = "Punctuation" if "-P-" in sk else "Grammar"
        out.append(dict(y=int(y), sk=sk, d=int(d), fmt="pick", t=t, ln=" ".join(toks), dg="", o=opts, a=ans, tw=[],
                        ex=ex, h=HINTS[sk], th=th, line=n))
    return out


def gp_kind(q):
    """Question type, for keeping the paper mix in each test set."""
    t = q["t"].lower()
    if q["fmt"] == "pick":
        return "Gp"
    if re.search(r"complete|fill|joins? the|best completes|replace", t) and "complete sentence" not in t:
        return "Gw"
    if re.search(r"^which (sentence|of these|option|is a|one of these|pair)", t) and not re.search(
            r"\b(noun|verb|adjective|adverb|command|question|compound|complex|voice|certain|formal|modifier|parallel|main clause|in which)", t):
        return "Gs"
    return "Gx"


def kinds_for(y):
    # Format mix from the 2008-2016 papers (circled mistake, unmarked mistake and, in Years 3 and 5,
    # "shade the bubble under the mistake") plus the online test's audio dictation.
    if y in ("3", "5"):
        return ["proof", "find", "dictate", "proof", "spot", "find", "dictate", "proof", "find", "dictate"]
    return ["proof", "find", "dictate"]


# Mix from the 2008-2016 papers: about half spelling; in grammar and punctuation about a third
# "which word/words complete the sentence", a third "which sentence is correct / punctuated
# correctly", a fifth about word types and sentence parts, and a few "where does the mark go".
SPLIT = {"S": 0.5, "Gw": 0.16, "Gs": 0.18, "Gx": 0.11, "Gp": 0.05}


def batch(y, sp, gp, R):
    kinds = kinds_for(y)
    sq = []
    for i, it in enumerate(sp):
        q = spell_q(y, it, kinds[i % len(kinds)], R)
        q["_kind"] = "S"
        sq.append(q)
    for q in gp:
        q["_kind"] = gp_kind(q)
    return sq + gp


def rebalance(test, practice, sets, size, R, prefix, n0, q0):
    """Batch 2 only: swap questions of the same difficulty between sets (and with the practice pool)
    so every set is about half spelling and doesn't repeat a skill, then renumber the batch."""
    byid = {q["id"]: q for q in test + practice}
    groups = {sid: [byid[i] for i in ids] for sid, ids in sets.items()}
    groups["P"] = practice[:]

    def cost(k):
        if k == "P":
            return 0
        qs = groups[k]
        sp = sum(q["_kind"] == "S" for q in qs)
        sk = collections.Counter(q["sk"] for q in qs)
        return (sp - size / 2) ** 2 + 2 * sum(v - 1 for v in sk.values() if v > 1)
    keys = list(groups)
    for _ in range(60000):
        a, b = R.sample(keys, 2)
        if a == "P":
            a, b = b, a
        ia, ib = R.randrange(len(groups[a])), R.randrange(len(groups[b]))
        qa, qb = groups[a][ia], groups[b][ib]
        if qa["d"] != qb["d"] or qa["_kind"] == qb["_kind"]:
            continue
        before = cost(a) + cost(b)
        groups[a][ia], groups[b][ib] = qb, qa
        if cost(a) + cost(b) > before:
            groups[a][ia], groups[b][ib] = qa, qb
    order = list(dict.fromkeys(k[0] for k in SPLIT))
    test, out_sets, n = [], {}, n0
    for sid in sorted((k for k in groups if k != "P"), key=lambda k: (k[0], int(k[1:]))):
        qs = sorted(groups[sid], key=lambda q: (order.index(q["_kind"][0]), q["d"], q["sk"]))
        ids = []
        for q in qs:
            n += 1
            q["id"] = f"{prefix}-T-{n:04d}"
            q["pool"] = "test"
            ids.append(q["id"])
            test.append(q)
        out_sets[sid] = ids
    practice = sorted(groups["P"], key=lambda q: (q["sk"], q["d"]))
    for i, q in enumerate(practice, q0 + 1):
        q["id"] = f"{prefix}-Q-{i:04d}"
        q["pool"] = "practice"
    return test, practice, out_sets


def main(out_json, out_xlsx):
    questions, sets = [], {}
    for y in YEARS:
        # Batch 1 (sets A1..F2): exactly as first built, so ids and sets never change.
        sp = spelling_items(y)
        gp = gp_items(y) + pick_items(y)
        if not sp and not gp:
            continue
        test, practice, ysets = assemble(batch(y, sp, gp, R), y, SET_SIZE[y], VERSIONS, R, prefix=f"C{y}", split=SPLIT)
        # Batch 2 (sets A3..F6 and more practice): the "-b" source files, with their own random seed.
        R2 = random.Random(3000 + int(y))
        sp2 = spelling_items(y, "-b")
        gp2 = gp_items(y, "-b", R2) + pick_items(y, "-b")
        dup = {it["w"].lower() for it in sp} & {it["w"].lower() for it in sp2}
        if dup:
            raise SystemExit(f"Year {y}: spelling words in both batches: {sorted(dup)}")
        test2, practice2, ysets2 = [], [], {}
        if sp2 or gp2:
            test2, practice2, ysets2 = assemble(batch(y, sp2, gp2, R2), y, SET_SIZE[y], VERSIONS2, R2, prefix=f"C{y}",
                                                split=SPLIT, v0=VERSIONS + 1, n0=len(test), q0=len(practice))
            test2, practice2, ysets2 = rebalance(test2, practice2, ysets2, SET_SIZE[y], R2, f"C{y}", len(test), len(practice))
        questions += test + practice + test2 + practice2
        sets[y] = dict(sorted({**ysets, **ysets2}.items(), key=lambda kv: (kv[0][0], int(kv[0][1:]))))
        print(f"Year {y}: batch 1 {len(sp)} spelling + {len(gp)} grammar/punctuation -> {len(test)} test, {len(practice)} practice; "
              f"batch 2 {len(sp2)} + {len(gp2)} -> {len(test2)} test, {len(practice2)} practice")
    for q in questions:
        q.pop("_kind", None)
        q.pop("line", None)
        q["st"] = STATUS
        if not q.get("ln"):
            q.pop("ln", None)
    bank = dict(domain="conventions", strands=STRANDS,
                skills={k: v for k, v in SKILLS.items() if any(q["sk"] == k for q in questions)},
                questions=questions, sets=sets)
    json.dump(bank, open(out_json, "w"), ensure_ascii=False, separators=(",", ":"))
    write_xlsx(bank, out_xlsx, "Language conventions")
    print("wrote", out_json, len(questions), "questions")


if __name__ == "__main__":
    main(*sys.argv[1:3])
