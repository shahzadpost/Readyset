"""Year 7 and Year 9 numeracy question templates.

Every template takes a difficulty level L (1-5, within the year) and returns one question,
or None when the random numbers did not suit. Each question records whether it belongs in the
non-calculator section ("nc"), the calculator section ("calc") or either ("any").
Pictures are drawn here from the question's own numbers (q["svg"]).

Run build79.py to turn these templates into the bank, the test sets and the spreadsheet.
"""
import math, random
from fractions import Fraction as F
from diagrams import svg, text, line, poly, rect, solid, INK, TEAL, TL, YL, YLL, GRID

R = random.Random(2029)
NAMES = ["Ava", "Liam", "Mia", "Noah", "Aisha", "Jack", "Priya", "Lucas", "Zara", "Kai", "Mei", "Oliver", "Sofia",
         "Arjun", "Chloe", "Tom", "Leila", "Ethan", "Nia", "Hamish", "Yusuf", "Grace", "Ruby", "Sam", "Anh",
         "Matilda", "Jai", "Isla", "Omar", "Hana", "Billy", "Tahlia", "Ravi", "Lola", "Finn", "Amira", "Henry"]
def nm(): return R.choice(NAMES)
def ri(a, b): return R.randint(a, b)
def ch(x): return R.choice(x)

# ---------- number formatting ----------
def nf(x, dp=None):
    """Format a number: thousands commas, no trailing zeros (or fixed dp)."""
    if isinstance(x, F):
        x = float(x)
    if dp is not None:
        s = f"{x:,.{dp}f}"
    elif float(x) == int(round(x)) and abs(x - round(x)) < 1e-9:
        s = f"{int(round(x)):,}"
    else:
        s = f"{x:,.6f}".rstrip("0").rstrip(".")
    return s

def money(x):
    """$12.50, or -$3.20 written with a real minus sign."""
    s = f"${abs(x):,.2f}"
    return ("-" if x < 0 else "") + s

def fr(q, mixed=True):
    q = F(q)
    if q.denominator == 1: return nf(q.numerator)
    if mixed and abs(q) > 1:
        w = int(abs(q)) * (1 if q > 0 else -1); r = abs(q - w)
        return f"{w} {r.numerator}/{r.denominator}"
    return f"{q.numerator}/{q.denominator}"

def pl(n, word): return f"{n} {word}{'' if n == 1 else 's'}"
def deg(x): return f"{nf(x)}°"

# ---------- question builder ----------
STRAND = {"N": "NA", "A": "NA", "M": "MG", "S": "MG", "D": "SP", "P": "SP"}

def Q(sk, L, text_, ans, wrong=(), ex="", h="", steps="One-step", mode="any", th="Understanding",
      dg="", pic="", typed=False, sort=True, fmt=None, extra=None):
    """wrong = [(value, mistake label)]. Options are de-duplicated; needs 3 good distractors for mc."""
    q = dict(sk=sk, d=L, t=text_, ex=ex, h=h, steps=steps, mode=mode, th=th, dg=dg, svg=pic)
    if extra: q.update(extra)
    if fmt in ("multi", "order"):
        q.update(fmt=fmt, a=ans, o=wrong, tw=[])
        return q
    ans = str(ans)
    seen = {ans}; opts = [(ans, "")]
    for v, l in wrong:
        v = str(v)
        if v in seen or not l: continue
        seen.add(v); opts.append((v, l))
    if typed:
        q.update(fmt="typed", a=ans, o=[], tw=[list(o) for o in opts[1:]])
        return q
    if len(opts) < 4: return None
    opts = opts[:4]
    if sort and all(_key(v) is not None for v, _ in opts):
        opts.sort(key=lambda o: _key(o[0]))
    elif not sort:
        R.shuffle(opts)
    q.update(fmt="mc", a=ans, o=[list(o) for o in opts], tw=[])
    return q

def _key(s):
    s = s.replace(",", "").replace("$", "").replace("°", "").strip()
    neg = s.startswith("-")
    s2 = s.lstrip("-")
    try:
        if " " in s2 and "/" in s2:
            w, f = s2.split(" ", 1); v = int(w) + F(f)
        elif "/" in s2 and " " not in s2: v = F(s2)
        else:
            tok = s2.split(" ")[0].rstrip("%")
            v = F(tok)
        return float(-v if neg else v)
    except Exception:
        return None

def typed_ok(ans):
    """Answers a child can type: plain numbers, money, simple decimals."""
    import re
    return bool(re.fullmatch(r"-?\$?[\d,]+(\.\d+)?", str(ans)))

# ---------- small drawing helpers ----------
def tri_svg(A, B, C, labels=(), marks=(), w=320, h=240, label=""):
    b = [poly([A, B, C], TL, INK, 2.5)]
    for (x, y, s) in labels: b.append(text(x, y, s, 16, weight=700))
    for m in marks: b.append(m)
    return svg(w, h, "".join(b), label)

def arc(cx, cy, r, a1, a2, c=TEAL):
    """Angle arc from a1 to a2 (degrees, maths convention, y up)."""
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy - r * math.sin(math.radians(a1))
    x2, y2 = cx + r * math.cos(math.radians(a2)), cy - r * math.sin(math.radians(a2))
    large = 1 if (a2 - a1) % 360 > 180 else 0
    return f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {large} 0 {x2:.1f},{y2:.1f}" fill="none" stroke="{c}" stroke-width="2.5"/>'

def ray(cx, cy, a, L):
    return (cx + L * math.cos(math.radians(a)), cy - L * math.sin(math.radians(a)))

def angle_label(cx, cy, a1, a2, r, s, size=15):
    m = math.radians((a1 + a2) / 2)
    return text(cx + r * math.cos(m), cy - r * math.sin(m) + 5, s, size, weight=700)

def grid_plane(pts, lo=-6, hi=6, S=24, label="Coordinate grid", lines=()):
    n = hi - lo; ox, oy = 30, 20
    X = lambda x: ox + (x - lo) * S; Y = lambda y: oy + (hi - y) * S
    b = []
    for i in range(n + 1):
        v = lo + i
        b.append(line(X(v), Y(lo), X(v), Y(hi), GRID, 1)); b.append(line(X(lo), Y(v), X(hi), Y(v), GRID, 1))
    if lo < 0 < hi:
        b.append(line(X(lo), Y(0), X(hi), Y(0), INK, 2.5)); b.append(line(X(0), Y(lo), X(0), Y(hi), INK, 2.5))
        for v in range(lo, hi + 1):
            if v == 0: continue
            if v % 2 == 0 or n <= 8:
                b.append(text(X(v), Y(0) + 17, nf(v), 12)); b.append(text(X(0) - 10, Y(v) + 4, nf(v), 12, 'end'))
        b.append(text(X(hi) + 12, Y(0) + 5, "x", 15, weight=700)); b.append(text(X(0), Y(hi) - 6, "y", 15, weight=700))
    else:
        b.append(line(X(lo), Y(lo), X(hi), Y(lo), INK, 2.5)); b.append(line(X(lo), Y(lo), X(lo), Y(hi), INK, 2.5))
        for v in range(lo, hi + 1):
            b.append(text(X(v), Y(lo) + 17, nf(v), 12)); b.append(text(X(lo) - 8, Y(v) + 4, nf(v), 12, 'end'))
    for (x1, y1, x2, y2) in lines:
        b.append(line(X(x1), Y(y1), X(x2), Y(y2), TEAL, 3))
    for (x, y, s) in pts:
        b.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5.5" fill="{YL}" stroke="{INK}" stroke-width="2"/>')
        b.append(text(X(x) + 9, Y(y) - 9, s, 16, 'start', 700).replace('<text ', '<text stroke="#fff" stroke-width="4" paint-order="stroke" '))
    return svg(2 * ox + n * S + 10, 2 * oy + n * S + 10, "".join(b), label)

def bar_chart(cats, vals, title, ylab, step):
    top = max(vals); hi = step * math.ceil(top / step) + (step if top % step == 0 else 0)
    ox, oy, W, H = 60, 34, 70 * len(cats) + 20, 220
    Y = lambda v: oy + H - v * H / hi
    b = [text(ox + W / 2, 20, title, 16, weight=700)]
    for v in range(0, hi + 1, step):
        b.append(line(ox, Y(v), ox + W, Y(v), GRID, 1)); b.append(text(ox - 8, Y(v) + 5, nf(v), 13, 'end'))
    for i, (c, v) in enumerate(zip(cats, vals)):
        x = ox + 20 + i * 70
        b.append(rect(x, Y(v), 46, oy + H - Y(v), TEAL if i % 2 == 0 else YL, INK, 1.5))
        b.append(text(x + 23, oy + H + 20, c, 13))
    b.append(line(ox, oy, ox, oy + H, INK, 2.5)); b.append(line(ox, oy + H, ox + W, oy + H, INK, 2.5))
    b.append(f'<text x="16" y="{oy + H / 2}" font-size="13" text-anchor="middle" transform="rotate(-90 16 {oy + H / 2})" fill="{INK}" font-family="Lexend,Arial,sans-serif">{ylab}</text>')
    return svg(ox + W + 16, oy + H + 34, "".join(b), f"Column graph: {title}")

def table_svg(head, rows, label):
    cw = [max(70, 10 * max(len(str(r[i])) for r in [head] + rows) + 24) for i in range(len(head))]
    rh = 36; b = []; y = 6
    for ri_, r in enumerate([head] + rows):
        x = 6
        for i, c in enumerate(r):
            b.append(rect(x, y, cw[i], rh, TL if ri_ == 0 or i == 0 else "#fff", INK, 1.5))
            b.append(text(x + cw[i] / 2, y + 24, str(c), 15, weight=700 if ri_ == 0 or i == 0 else 400))
            x += cw[i]
        y += rh
    return svg(sum(cw) + 12, y + 8, "".join(b), label)

def dim(x1, y1, x2, y2, s, off=16, side=1):
    """Measurement label at the middle of a side, pushed outward."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1; Ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / Ln * side, dx / Ln * side
    return text(mx + nx * off, my + ny * off + 5, s, 15, weight=700)

def right_mark(x, y, dx, dy, s=12):
    """Small square in the corner at (x, y) with legs along (dx,0) and (0,dy) directions (signs)."""
    return f'<path d="M{x + dx * s},{y} L{x + dx * s},{y + dy * s} L{x},{y + dy * s}" fill="none" stroke="{INK}" stroke-width="2"/>'

# =====================================================================
# YEAR 7  (the Year 7 test mostly covers Year 6 content, some Year 5 and 7)
# =====================================================================
PLACE = ["thousands", "hundreds", "tens", "ones", "tenths", "hundredths", "thousandths"]

def y7_n01(L):
    sk = "Y7-N-01"
    if L == 1:
        digs = R.sample(range(1, 10), 4); x = f"{digs[0]}.{digs[1]}{digs[2]}{digs[3]}"
        k = ri(1, 3); d = digs[k]; name = PLACE[3 + k]
        others = [p for p in ("ones", "tenths", "hundredths", "thousandths") if p != name]
        w = [(f"{d} {p}", "mixed up the decimal place names") for p in others]
        return Q(sk, 1, f"What is the value of the digit {d} in {x}?", f"{d} {name}", w,
                 f"After the decimal point the places are tenths, hundredths, thousandths. The {d} is in the {name} place.",
                 "Count the places after the decimal point.", mode="nc", th="Fluency", sort=False)
    if L == 2:
        w_ = ri(2, 8); a, b = ri(1, 8), ri(1, 9)
        vals = [f"{w_}.{a}", f"{w_}.{a}{b}", f"{w_}.0{b}", f"{w_}.{a+1}"]
        vals = list(dict.fromkeys(vals))
        if len(vals) < 4: return None
        right = sorted(vals, key=float)
        if right == vals: R.shuffle(vals)
        long_first = sorted(vals, key=lambda v: (len(v), v))
        rev = right[::-1]
        w = [(", ".join(long_first), "ordered by how many digits instead of by value"), (", ".join(rev), "ordered from largest to smallest"),
             (", ".join(sorted(vals, key=lambda v: int(v.split('.')[1]))), "treated the decimal part as a whole number")]
        return Q(sk, 2, f"Which list is in order from smallest to largest?", ", ".join(right), w,
                 "Compare tenths first, then hundredths. " + " < ".join(right) + ".", "Write them all with the same number of decimal places.", mode="nc", sort=False)
    if L == 3:
        w_ = ri(1, 9); t = ri(1, 7)
        lo, hi = f"{w_}.{t}", f"{w_}.{t+1}"; ans = f"{w_}.{t}{ri(1, 9)}"
        w = [(f"{w_}.0{t}", "thought a smaller decimal was in between"), (f"{w_}.{t+1}{ri(1, 9)}", "went past the upper number"),
             (f"{w_+1}.{t}", "changed the whole number")]
        return Q(sk, 3, f"Which number is between {lo} and {hi}?", ans, w,
                 f"{lo} = {lo}0 and {hi} = {hi}0, so {ans} is between them.", "Add a zero to make the decimals the same length.", mode="nc")
    if L == 4:
        o, h_, t_ = ri(2, 9), ri(1, 9), ri(1, 9)
        ten = ri(1, 9)
        if R.random() < .5:
            ans = f"{o}.0{h_}{t_}"
            txt = f"Which number has {pl(o, 'one')}, {pl(h_, 'hundredth')} and {pl(t_, 'thousandth')}?"
            w = [(f"{o}.{h_}{t_}", "left out the zero in the tenths place"), (f"{o}.{h_}0{t_}", "put the digits in the wrong places"), (f"{o}.00{h_}{t_}", "added too many zeros")]
            ex = f"There are no tenths, so the tenths digit is 0: {ans}."
        else:
            ans = f"{o}.{ten}0{t_}"
            txt = f"Which number has {pl(o, 'one')}, {pl(ten, 'tenth')} and {pl(t_, 'thousandth')}?"
            w = [(f"{o}.{ten}{t_}", "left out the zero in the hundredths place"), (f"{o}.{t_}0{ten}", "put the digits in the wrong places"), (f"{o}.{ten}00{t_}", "added too many zeros")]
            ex = f"There are no hundredths, so that digit is 0: {ans}."
        return Q(sk, 4, txt, ans, w, ex, "Write each place in order: ones . tenths hundredths thousandths", mode="nc")
    m, th_, o = ri(2, 9), ri(10, 90), ri(1, 9)
    ans = m * 1_000_000 + th_ * 1000 + o
    w = [(nf(m * 1_000_000 + th_ * 10000 + o), "put the thousands in the wrong place"), (nf(m * 1_000_000 + th_ * 1000 + o * 100), "put the ones in the hundreds place"),
         (nf(m * 100_000 + th_ * 1000 + o), "used too few zeros for a million")]
    return Q(sk, 5, f"Which number is {m} million, {th_} thousand and {o}?", nf(ans), w,
             f"{m} million = {nf(m*1_000_000)}, {th_} thousand = {nf(th_*1000)}. Together with {o}: {nf(ans)}.", "A million has 6 zeros.", mode="nc", th="Understanding")

def y7_n02(L):
    sk = "Y7-N-02"
    if L == 1:
        a, b = ri(2, 9), ri(5, 14)
        ans = b - a
        if ans == 0: return None
        town = ch(["Ballarat", "Canberra", "Thredbo", "Orange", "Hobart", "Mount Buller"])
        return Q(sk, 1, f"At 6 am in {town} the temperature was -{a}°C. By midday it was {b}°C warmer. What was the temperature at midday?",
                 f"{ans}°C", [(f"{a + b}°C", "added the numbers without the negative"), (f"-{a + b}°C", "went down instead of up"), (f"{-ans}°C", "got the sign wrong")],
                 f"Start at -{a} and go up {b}: -{a} + {b} = {ans}.", "Use a number line, moving up from -" + str(a) + ".", mode="nc")
    if L == 2:
        vs = R.sample(range(1, 15), 4); neg = [-v for v in vs[:3]] + [vs[3]]
        ans = min(neg)
        w = [(nf(n), l) for n, l in [(max(neg[:3]), "thought the negative number closest to zero was the smallest"), (neg[3], "picked the largest number"), (sorted(neg)[1], "did not compare all the negatives")]]
        return Q(sk, 2, "Which of these numbers is the smallest: " + ", ".join(nf(n) for n in R.sample(neg, 4)) + "?", nf(ans), w,
                 f"On a number line, {nf(ans)} is furthest to the left, so it is the smallest.", "Negative numbers further from zero are smaller.", mode="nc", th="Fluency")
    if L == 3:
        a, b = ri(2, 12), ri(3, 15)
        return Q(sk, 3, f"How many units apart are -{a} and {b} on a number line?", a + b,
                 [(abs(b - a), "subtracted the numbers without the sign"), (a + b - 1, "counted the marks instead of the jumps"), (a + b + 1, "counted both end points")],
                 f"From -{a} to 0 is {a}, and from 0 to {b} is {b}. Total {a + b}.", "Split the jump at zero.", mode="nc", typed=R.random() < .4)
    if L == 4:
        bal = ri(3, 9) * 10 + 5; spend = bal + ri(1, 6) * 10 + 7
        ans = bal - spend
        return Q(sk, 4, f"{nm()} had {money(bal)} in a bank account and then paid a bill of {money(spend)}. What is the balance of the account now?",
                 money(ans), [(money(-ans), "forgot the account is now below zero"), (money(bal + spend), "added instead of subtracting"), (money(ans - 10), "subtracted incorrectly")],
                 f"{bal} - {spend} = {ans}. The account is {money(-ans)} below zero, written {money(ans)}.", "", steps="Multi-step", mode="any", sort=False)
    s0, d1, u1 = ri(2, 8), ri(9, 16), ri(3, 9)
    t1 = s0 - d1; t2 = t1 + u1
    return Q(sk, 5, f"At midnight on a mountain the temperature was {s0}°C. It fell {d1} degrees by 4 am, then rose {u1} degrees by 9 am. What was the temperature at 9 am?",
             f"{t2}°C", [(f"{s0 + d1 - u1}°C", "rose then fell instead of fell then rose"), (f"{-t2}°C", "got the sign wrong"), (f"{t1}°C", "stopped after the first change")],
             f"{s0} - {d1} = {t1}, then {t1} + {u1} = {t2}.", "Do one change at a time.", steps="Multi-step", mode="any", th="Problem-solving")

def primes_upto(n): return [p for p in range(2, n + 1) if all(p % d for d in range(2, int(p ** .5) + 1))]
PR = primes_upto(100)

def y7_n03(L):
    sk = "Y7-N-03"
    if L == 1:
        p = ch([p for p in PR if 20 < p < 90])
        comps = [c for c in range(p - 12, p + 13) if c % 2 and c % 5 and any(c % d == 0 for d in range(3, c))]
        if len(comps) < 3: return None
        w = [(c, "picked an odd number that is not prime") for c in R.sample(comps, 3)]
        return Q(sk, 1, "Which of these is a prime number?", p, w, f"{p} has only two factors, 1 and {p}. The others can be divided by a smaller number, e.g. " +
                 ", ".join(f"{c} = {next(d for d in range(3, c) if c % d == 0)} × {c // next(d for d in range(3, c) if c % d == 0)}" for c, _ in w[:2]) + ".",
                 "A prime has exactly two factors.", mode="nc", th="Fluency")
    if L == 2:
        n = ch([36, 48, 60, 72, 84, 90, 96])
        f = ch([d for d in range(6, 20) if n % d == 0])
        non = [d for d in range(5, 25) if n % d]
        w = [(d, "picked a number that does not divide evenly") for d in R.sample(non, 3)]
        return Q(sk, 2, f"Which number is a factor of {n}?", f, w, f"{n} ÷ {f} = {n // f} with no remainder, so {f} is a factor.", "Try dividing.", mode="nc")
    if L == 3:
        a, b = ch([(24, 36), (18, 30), (28, 42), (32, 48), (45, 60), (36, 54), (40, 56)])
        g = math.gcd(a, b)
        w = [(min(a, b), "chose the smaller number"), (g // 2 if g % 2 == 0 else g * 2, "found a common factor that is not the highest"), (a * b // g, "found the lowest common multiple")]
        return Q(sk, 3, f"What is the highest common factor of {a} and {b}?", g, w, f"Factors common to both include {', '.join(str(d) for d in range(1, g + 1) if g % d == 0)}. The highest is {g}.",
                 "List the factors of each number.", mode="nc", typed=R.random() < .4)
    if L == 4:
        kind = ch(["square", "triangular"])
        if kind == "square":
            ans = ch([n * n for n in range(5, 12)]); cands = [x for x in range(ans - 10, ans + 11) if int(x ** .5) ** 2 != x]
            w = [(x, "chose a number that is not a square") for x in R.sample(cands, 3)]
            return Q(sk, 4, "Which of these is a square number?", ans, w, f"{ans} = {int(ans ** .5)} × {int(ans ** .5)}.", "A square number is a number times itself.", mode="nc")
        tris = [n * (n + 1) // 2 for n in range(4, 13)]; ans = ch(tris)
        cands = [x for x in range(ans - 8, ans + 9) if x not in tris]
        w = [(x, "chose a number that is not triangular") for x in R.sample(cands, 3)]
        n = tris.index(ans) + 4
        return Q(sk, 4, "Triangular numbers are 1, 3, 6, 10, 15, ... Which of these is also a triangular number?", ans, w,
                 f"Keep adding 1 more each time: {ans} = 1 + 2 + ... + {n}.", "Add 6, then 7, then 8 ...", mode="nc", th="Reasoning")
    # L5 multi-select
    lo = ri(30, 70); nums = list(range(lo, lo + 12))
    pick = R.sample(nums, 6); primes = [x for x in pick if x in PR]
    if not (1 <= len(primes) <= 3): return None
    pick.sort()
    return Q(sk, 5, "Select all the prime numbers.", "|".join(str(p) for p in primes), [[str(x), "" if x in PR else "not prime"] for x in pick],
             "The primes are " + ", ".join(map(str, primes)) + ". Each other number has a factor other than 1 and itself.", "Check divisibility by 2, 3, 5 and 7.",
             mode="nc", th="Reasoning", fmt="multi")

def y7_n04(L):
    sk = "Y7-N-04"
    if L == 1:
        a, b = ch([(3, 4), (2, 3), (2, 5), (3, 5), (5, 6), (3, 8), (4, 5)]); k = ri(2, 4)
        ans = f"{a*k}/{b*k}"
        w = [(f"{a*k}/{b}", "multiplied only the top"), (f"{a+k}/{b+k}", "added the same number to top and bottom"), (f"{b}/{a}", "turned the fraction upside down")]
        return Q(sk, 1, f"Which fraction is equal to {a}/{b}?", ans, w, f"Multiply top and bottom by {k}: {a}/{b} = {ans}.", "Do the same to the top and bottom.", mode="nc", th="Fluency")
    if L == 2:
        fs = R.sample([F(2, 3), F(3, 5), F(5, 8), F(7, 12), F(3, 4), F(4, 7), F(5, 9), F(7, 10)], 4)
        mx = max(fs); big_den = max(fs, key=lambda f: f.denominator); big_num = max(fs, key=lambda f: f.numerator)
        w = []
        for f in fs:
            if f == mx: continue
            l = "chose the largest denominator" if f == big_den else "chose the largest numerator" if f == big_num else "did not compare the fractions as decimals"
            w.append((fr(f), l))
        return Q(sk, 2, "Which fraction is the largest: " + ", ".join(fr(f) for f in fs) + "?", fr(mx), w,
                 "As decimals: " + ", ".join(f"{fr(f)} ≈ {float(f):.2f}" for f in fs) + f". {fr(mx)} is largest.", "Change each to a decimal or a common denominator.", mode="nc")
    if L == 3:
        d = ri(3, 8); w_ = ri(2, 5); r = ri(1, d - 1)
        if math.gcd(r, d) != 1: return None
        n = w_ * d + r
        ans = f"{w_} {r}/{d}"
        w = [(f"{r} {w_}/{d}", "swapped the whole number and the remainder"), (f"{w_ - 1} {r + d}/{d}", "did not take out all the wholes"), (f"{w_} {r}/{n}", "used the wrong denominator")]
        return Q(sk, 3, f"Which mixed number is equal to {n}/{d}?", ans, w, f"{n} ÷ {d} = {w_} remainder {r}, so {n}/{d} = {ans}.", "How many whole groups of " + str(d) + " are in " + str(n) + "?", mode="nc")
    if L == 4:
        lo, hi = ch([(F(1, 2), F(3, 4)), (F(1, 3), F(1, 2)), (F(2, 5), F(3, 5)), (F(1, 4), F(1, 2))])
        cands = [F(n, d) for d in range(3, 13) for n in range(1, d) if math.gcd(n, d) == 1]
        inside = [f for f in cands if lo < f < hi and f.denominator not in (lo.denominator, hi.denominator)]
        outside = [f for f in cands if not (lo <= f <= hi)]
        if not inside: return None
        ans = ch(inside); w = [(fr(f), "did not check the size of the fraction") for f in R.sample(outside, 3)]
        return Q(sk, 4, f"Which fraction is between {fr(lo)} and {fr(hi)}?", fr(ans), w,
                 f"{fr(lo)} = {float(lo):.3g}, {fr(hi)} = {float(hi):.3g}, and {fr(ans)} ≈ {float(ans):.3f}, which is between them.", "Change them all to decimals.", mode="nc", th="Reasoning")
    fs = R.sample([F(1, 2), F(2, 3), F(3, 4), F(5, 8), F(3, 5), F(7, 10), F(5, 6), F(2, 5), F(3, 8)], 4)
    fs = list({float(f): f for f in fs}.values())
    if len(fs) < 4: return None
    order = sorted(fs)
    return Q(sk, 5, "Put these fractions in order from smallest to largest.", "|".join(fr(f) for f in order), [[fr(f), ""] for f in fs],
             " < ".join(f"{fr(f)} ({float(f):.3g})" for f in order), "Change each to a decimal first.", mode="nc", th="Reasoning", fmt="order",
             extra=dict(slots=["Smallest", "", "", "Largest"]))

def y7_n05(L):
    sk = "Y7-N-05"
    if L in (1, 2):
        d = ch([4, 6, 8, 10, 12]); d2 = ch([x for x in (2, 3, 4, 5, 6) if d % x == 0 and x != d])
        a = ri(1, d2 - 1); b = ri(1, d - 1)
        s = F(a, d2) + F(b, d)
        if s >= 1 or math.gcd(a, d2) != 1: return None
        w = [(f"{a + b}/{d2 + d}", "added the tops and the bottoms"), (f"{a + b}/{d}", "added the tops without making the denominators the same"),
             (fr(s + F(1, d)), "made a mistake when changing to the same denominator")]
        return Q(sk, L, f"What is {a}/{d2} + {b}/{d}?", fr(s), w, f"{a}/{d2} = {a * d // d2}/{d}. {a * d // d2}/{d} + {b}/{d} = {a * d // d2 + b}/{d}" +
                 (f" = {fr(s)}." if s.denominator != d else "."), "Make the denominators the same first.", mode="nc", th="Fluency")
    if L == 3:
        d = ch([6, 8, 10, 12]); d2 = ch([x for x in (2, 3, 4, 5) if d % x == 0])
        a = ri(1, d2 - 1); b = ri(1, d - 1)
        s = F(a, d2) - F(b, d)
        if s <= 0 or math.gcd(a, d2) != 1: return None
        w = [(f"{abs(a - b)}/{abs(d2 - d)}" if d != d2 and a != b else "1/2", "subtracted the tops and the bottoms"), (f"{abs(a - b)}/{d}", "subtracted the tops without making the denominators the same"),
             (fr(s + F(1, d)), "made a mistake when changing to the same denominator")]
        return Q(sk, 3, f"What is {a}/{d2} - {b}/{d}?", fr(s), w, f"{a}/{d2} = {a * d // d2}/{d}. {a * d // d2}/{d} - {b}/{d} = {fr(s)}.", "Make the denominators the same first.", mode="nc")
    if L == 4:
        p, q = ri(1, 4), ri(1, 3); f1 = ch([F(1, 2), F(1, 4), F(3, 4)]); f2 = ch([F(1, 2), F(3, 4), F(1, 4)])
        s = p + f1 + q + f2
        w = [(fr(p + q + f1 + f2 - 1), "lost the extra whole when the fractions added to more than 1"), (fr(p + q + (f1.numerator + f2.numerator) / F(f1.denominator + f2.denominator)), "added tops and bottoms"),
             (fr(s + 1), "counted a whole twice")]
        return Q(sk, 4, f"What is {fr(p + f1)} + {fr(q + f2)}?", fr(s), w, f"Wholes: {p} + {q} = {p + q}. Fractions: {fr(f1)} + {fr(f2)} = {fr(f1 + f2)}. Total {fr(s)}.",
                 "Add the wholes, then the fractions.", mode="nc", th="Fluency")
    a, b = nm(), nm()
    d = ch([6, 8, 12]); f1 = F(1, ch([x for x in (2, 3, 4) if d % x == 0])); f2 = F(ri(1, 3), d)
    left = 1 - f1 - f2
    if left <= 0 or a == b: return None
    w = [(fr(f1 + f2), "found how much was eaten, not how much was left"), (fr(1 - f1), "only used the first amount"), (fr(left + F(1, d)), "made a mistake with the denominators")]
    return Q(sk, 5, f"{a} ate {fr(f1)} of a pizza and {b} ate {fr(f2)} of the same pizza. What fraction of the pizza was left?", fr(left), w,
             f"Eaten: {fr(f1)} + {fr(f2)} = {fr(f1 + f2)}. Left: 1 - {fr(f1 + f2)} = {fr(left)}.", "The whole pizza is 1.", steps="Multi-step", mode="nc", th="Problem-solving")

def y7_n06(L):
    sk = "Y7-N-06"
    if L == 1:
        d = ch([3, 4, 5, 8]); n = d * ri(6, 15)
        return Q(sk, 1, f"What is 1/{d} of {n}?", n // d, [(n * d, "multiplied instead of dividing"), (n - d, "subtracted"), (n // d + d, "made a division mistake")],
                 f"1/{d} of {n} = {n} ÷ {d} = {n // d}.", "Divide by the bottom number.", mode="nc", th="Fluency", typed=R.random() < .4)
    if L == 2:
        d = ch([3, 4, 5, 6, 8]); a = ri(2, d - 1)
        if math.gcd(a, d) != 1: return None
        n = d * ri(4, 12); ans = n // d * a
        return Q(sk, 2, f"What is {a}/{d} of {n}?", ans, [(n // d, "found only 1/" + str(d)), (n * a // d + a, "added the numerator"), (n - n // d, "took away one part")],
                 f"1/{d} of {n} = {n // d}. So {a}/{d} = {a} × {n // d} = {ans}.", "Find one part first.", mode="nc", th="Fluency", typed=R.random() < .4)
    if L == 3:
        d = ch([3, 4, 5]); a = ri(1, d - 1); n = d * ri(5, 9)
        part = n // d * a
        return Q(sk, 3, f"There are {n} students in a class. {a}/{d} of them walk to school. How many students do not walk to school?", n - part,
                 [(part, "found the students who walk"), (n // d if a > 1 else n - 2 * part, "found one part only" if a > 1 else "took away twice"), (n - n // d if a > 1 else n + part, "took away only one part" if a > 1 else "added instead of taking away")],
                 f"Walk: {a}/{d} of {n} = {part}. Do not walk: {n} - {part} = {n - part}.", "", steps="Multi-step", mode="any", th="Problem-solving")
    if L == 4:
        d = ch([5, 6, 8, 9]); a = ri(2, d - 1)
        if math.gcd(a, d) != 1: return None
        whole = d * ri(4, 12); part = whole // d * a
        return Q(sk, 4, f"{a}/{d} of a number is {part}. What is the number?", whole,
                 [(part * a // d if part * a % d == 0 else part * a, "found a fraction of the given number"), (part // a, "found one part only"), (part + a + d, "added instead")],
                 f"{part} ÷ {a} = {part // a} is 1/{d}. The whole is {part // a} × {d} = {whole}.", "Find 1/" + str(d) + " first.", mode="any", th="Reasoning", typed=True)
    tot = ch([60, 80, 120, 240]) ; f1 = F(1, ch([4, 3])); f2 = F(1, ch([2, 3, 4]))
    a1 = tot * f1; rem = tot - a1; a2 = rem * f2; left = rem - a2
    if a1.denominator != 1 or a2.denominator != 1: return None
    return Q(sk, 5, f"{nm()} had ${tot}. They spent {fr(f1)} of it on a game, then spent {fr(f2)} of what was left on lunch. How much money is left?",
             f"${int(left)}", [(f"${int(tot - a1 - tot * f2)}", "took the second fraction of the whole amount"), (f"${int(rem)}", "stopped after the first step"), (f"${int(a2)}", "found the lunch cost")],
             f"Game: {fr(f1)} of {tot} = {int(a1)}, leaving {int(rem)}. Lunch: {fr(f2)} of {int(rem)} = {int(a2)}. Left: ${int(left)}.", "The second fraction is of what was left.", steps="Multi-step", mode="any", th="Problem-solving")

def y7_n07(L):
    sk = "Y7-N-07"
    if L == 1:
        a = round(ri(11, 99) / 10, 1); b = round(ri(101, 999) / 100, 2); s = round(a + b, 2)
        bad = round(a / 10 + b, 2) if a < 10 else s + 1
        return Q(sk, 1, f"What is {nf(a)} + {nf(b)}?", nf(s), [(nf(round(a * 10 / 100 + b, 2)), "lined up the last digits instead of the decimal points"), (nf(round(s + .1, 2)), "made a carrying mistake"), (nf(round(s - 1, 2)), "made an adding mistake")],
                 f"Line up the decimal points: {nf(a)}0 + {nf(b)} = {nf(s)}.", "Line up the decimal points.", mode="nc", th="Fluency")
    if L == 2:
        x = round(ri(101, 9999) / 100, 2); k = ch([10, 100, 1000]); op = ch(["×", "÷"])
        ans = x * k if op == "×" else x / k
        wr = x / k if op == "×" else x * k
        dp = lambda v: nf(round(v, 6))
        return Q(sk, 2, f"What is {nf(x)} {op} {k}?", dp(ans), [(dp(wr), "moved the digits the wrong way"), (dp(ans * 10), "moved one place too few" if op == "÷" else "moved one place too many"), (dp(ans / 10), "moved one place too few" if op == "×" else "moved one place too many")],
                 f"{op} {k} moves each digit {len(str(k)) - 1} places {'left' if op == '×' else 'right'} in the place value chart: {dp(ans)}.", "How many zeros in " + str(k) + "?", mode="nc", th="Fluency")
    if L == 3:
        a = ri(4, 12); b = round(ri(105, 399) / 100, 2)
        if b * 100 % 10 == 0: return None
        ans = round(a - b, 2); naive = round(a - int(b) + (b - int(b)), 2)
        return Q(sk, 3, f"What is {a} - {nf(b)}?", nf(ans), [(nf(naive), "subtracted the whole part and added the decimal part"), (nf(round(ans + 1, 2)), "forgot to trade a one"), (nf(round(ans + .1, 2)), "forgot to trade a tenth")],
                 f"Write {a} as {a}.00. {a}.00 - {nf(b)} = {nf(ans)}.", "Write the whole number with .00", mode="nc", typed=R.random() < .3)
    if L == 4:
        a, b = ri(2, 9), ri(2, 9); A, B = a / 10, ch([b / 10, b / 100])
        ans = round(A * B, 4)
        return Q(sk, 4, f"What is {nf(A)} × {nf(B)}?", nf(ans), [(nf(round(ans * 10, 4)), "put the decimal point in the wrong place"), (nf(round(ans / 10, 5)), "put the decimal point in the wrong place"), (nf(round(A + B, 3)), "added instead of multiplying")],
                 f"{a} × {b} = {a*b}. There are {1 + (2 if B < .1 else 1)} decimal places in the question, so the answer is {nf(ans)}.", "Multiply as whole numbers, then count decimal places.", mode="nc")
    a = ri(2, 9) * ch([3, 4, 6, 8]); bb = ch([.2, .3, .4, .5, .6, .8, .06, .04, .05])
    A = round(a * bb / 10, 3) if False else None
    q_ = ri(2, 9) * 10
    num_ = round(q_ * bb, 3)
    return Q(sk, 5, f"What is {nf(num_)} ÷ {nf(bb)}?", nf(q_), [(nf(q_ / 10), "moved the decimal point the wrong way"), (nf(q_ * 10), "moved the decimal point too far"), (nf(round(num_ * bb, 4)), "multiplied instead of dividing")],
             f"Multiply both numbers by {100 if bb < .1 else 10} so you divide by a whole number: {nf(round(num_ * (100 if bb < .1 else 10), 2))} ÷ {nf(round(bb * (100 if bb < .1 else 10)))} = {q_}.",
             "Make the number you divide by a whole number.", mode="nc", th="Reasoning")

def y7_n08(L):
    sk = "Y7-N-08"
    if L == 1:
        p = ch([10, 50]); n = ri(12, 99) * (10 if p == 10 else 2)
        ans = n * p // 100
        return Q(sk, 1, f"What is {p}% of {n}?", ans, [(n // 5 if p == 10 else n // 4, "used the wrong fraction"), (n - ans, "found what is left"), (n * p, "multiplied by " + str(p))],
                 f"{p}% = 1/{100 // p}. {n} ÷ {100 // p} = {ans}.", "", mode="nc", th="Fluency", typed=R.random() < .4)
    if L == 2:
        p = ch([25, 75, 20, 5]); n = ri(3, 30) * 20; ans = n * p // 100
        return Q(sk, 2, f"What is {p}% of {n}?", nf(ans), [(nf(n * p // 10), "used " + str(p) + " tenths"), (nf(n - ans), "found what is left"), (nf(n // p if n % p == 0 else ans + p), "divided by " + str(p))],
                 f"{p}% of {n} = {n} × {p}/100 = {nf(ans)}.", "10% is one tenth. 25% is one quarter.", mode="nc", th="Fluency")
    if L == 3:
        p = ri(12, 45); n = ri(12, 60) * 5; ans = round(n * p / 100, 2)
        return Q(sk, 3, f"What is {p}% of ${n}?", money(ans), [(money(n * p / 10), "divided by 10 instead of 100"), (money(n - ans), "found what is left"), (money(n / p), "divided by the percentage")],
                 f"{p}% of {n} = {p} ÷ 100 × {n} = {money(ans)}.", "Use the calculator: percentage ÷ 100 × amount.", mode="calc", th="Fluency", typed=R.random() < .3)
    if L == 4:
        price = ri(24, 180) + ch([0, .5, .95]); p = ch([10, 15, 20, 25, 30, 35, 40]); off = round(price * p / 100, 2); sale = round(price - off, 2)
        item = ch(["jacket", "pair of shoes", "skateboard", "backpack", "bike helmet", "jigsaw puzzle"])
        return Q(sk, 4, f"A {item} costs {money(price)}. In a sale it is {p}% off. What is the sale price?", money(sale),
                 [(money(off), "found the discount, not the sale price"), (money(price + off), "added the discount"), (money(price - p), "took away " + str(p) + " dollars")],
                 f"Discount = {p}% of {money(price)} = {money(off)}. Sale price = {money(price)} - {money(off)} = {money(sale)}.", "Find the discount, then subtract it.", steps="Multi-step", mode="calc", th="Problem-solving")
    tot = ch([20, 24, 25, 32, 40, 48, 50, 80]); part = ri(1, tot - 1); pc = part * 100 / tot
    if pc != int(pc): return None
    pc = int(pc)
    thing = ch(["students in a class play a sport", "questions on a quiz were answered correctly", "seeds in a tray sprouted", "shots at goal went in"])
    return Q(sk, 5, f"{part} out of {tot} {thing}. What percentage is this?", f"{pc}%", [(f"{part}%", "wrote the number as a percentage"), (f"{100 - pc}%", "found the other part"), (f"{round(tot / part * 10) if part else 1}%", "divided the wrong way")],
             f"{part} ÷ {tot} = {part / tot:g} = {pc}%.", "Divide the part by the total, then × 100.", mode="calc", th="Understanding")

def y7_n09(L):
    sk = "Y7-N-09"
    if L == 1:
        n = ri(1, 9)
        return Q(sk, 1, f"Which decimal is equal to {n}/10?", f"0.{n}", [(f"0.0{n}", "wrote hundredths"), (f"{n}.10", "wrote the fraction digits with a point"), (f"{n}.0", "wrote a whole number")],
                 f"{n} tenths = 0.{n}.", "", mode="nc", th="Fluency", sort=False)
    if L == 2:
        f = ch([F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5), F(1, 20), F(7, 20), F(9, 25)])
        pc = f * 100
        return Q(sk, 2, f"What is {fr(f)} as a percentage?", f"{nf(pc)}%", [(f"{f.numerator}{f.denominator}%", "wrote the digits side by side"), (f"{f.numerator}%", "used the numerator only"), (f"{nf(pc / 10)}%", "made a mistake converting")],
                 f"{fr(f)} = {f.numerator * (100 // f.denominator)}/100 = {nf(pc)}%.", "Make the denominator 100.", mode="nc", th="Fluency")
    if L == 3:
        d = ri(1, 9) / 100 if R.random() < .5 else ri(11, 99) / 1000
        pc = round(d * 100, 1)
        return Q(sk, 3, f"What is {nf(d)} as a percentage?", f"{nf(pc)}%", [(f"{nf(pc * 10)}%", "moved the decimal point too far"), (f"{nf(d)}%", "just added a % sign"), (f"{nf(pc / 10)}%", "moved the decimal point one place")],
                 f"Multiply by 100: {nf(d)} × 100 = {nf(pc)}%.", "Percent means out of 100.", mode="nc")
    if L == 4:
        f = ch([F(5, 8), F(3, 8), F(7, 8), F(2, 3), F(1, 3)])
        v = float(f)
        others = [round(v - .02, 2), round(v + ch([-.04, .04]) - 0.001, 3), v / 10]
        dec_ = round(v - .015, 3); pc = round(v * 100 - 3)
        items = [(fr(f), v), (nf(dec_), dec_), (f"{pc}%", pc / 100), (nf(round(v / 10, 3)), round(v / 10, 3))]
        if len({x[1] for x in items}) < 4: return None
        mx = max(items, key=lambda x: x[1])
        if mx[0] != fr(f): return None
        w = [(nf(round(v / 10, 3)), "thought more decimal digits means bigger"), (f"{pc}%", "compared 'per cent' digits with decimals"), (nf(dec_), "did not convert the fraction")]
        return Q(sk, 4, "Which is the largest: " + ", ".join(x[0] for x in R.sample(items, 4)) + "?", fr(f), w,
                 f"Change all to decimals: {fr(f)} = {v:.3g}, {nf(dec_)}, {pc}% = {pc / 100:g}, {nf(round(v / 10, 3))}. Largest is {fr(f)}.", "Write each as a decimal.", mode="nc", th="Reasoning", sort=False)
    f = ch([F(3, 8), F(5, 8), F(1, 8), F(7, 8), F(3, 16), F(5, 16)])
    v = float(f)
    return Q(sk, 5, f"What is {fr(f)} as a decimal?", nf(v), [(f"{f.numerator}.{f.denominator}", "wrote the digits with a point"), (nf(round(v * 10, 4)), "put the decimal point in the wrong place"), (nf(f.denominator / f.numerator if f.numerator > 1 else .8), "divided the wrong way")],
             f"{f.numerator} ÷ {f.denominator} = {nf(v)}.", "Divide the top by the bottom.", mode="nc", th="Fluency")

def y7_n10(L):
    sk = "Y7-N-10"
    if L == 1:
        a = ri(21, 89); b = ch([4, 5, 6, 7, 8, 9])
        return Q(sk, 1, f"What is {a} × {b}?", a * b, [(a * b - b, "multiplied by one less"), (a * b + 10, "made a carrying mistake"), (a + b, "added")],
                 f"{a} × {b} = {a // 10 * 10} × {b} + {a % 10} × {b} = {a // 10 * 10 * b} + {a % 10 * b} = {a * b}.", "Split the number into tens and ones.", mode="nc", th="Fluency", typed=R.random() < .4)
    if L == 2:
        b = ch([3, 4, 6, 7, 8, 9]); qq = ri(21, 99); a = b * qq
        return Q(sk, 2, f"What is {a} ÷ {b}?", qq, [(qq + 10, "made a mistake with the tens"), (qq - 1, "made a subtraction mistake"), (int(str(qq)[::-1]), "wrote the digits the wrong way round")],
                 f"{a} ÷ {b} = {qq} because {qq} × {b} = {a}.", "Check by multiplying back.", mode="nc", th="Fluency", typed=R.random() < .4)
    if L == 3:
        a = ri(12, 48); b = ch([25, 15, 35, 45, 24, 36])
        return Q(sk, 3, f"What is {a} × {b}?", nf(a * b), [(nf(a * (b // 10) * 10 + a), "multiplied the ones digit by 1"), (nf(a * b - a), "multiplied by one less"), (nf(a * b + 100), "made a carrying mistake")],
                 f"{a} × {b} = {a} × {b // 10 * 10} + {a} × {b % 10} = {nf(a * b // 10 * 10 - a * (b % 10) + a * (b % 10)) if False else nf(a * (b // 10 * 10))} + {a * (b % 10)} = {nf(a * b)}.", "Split " + str(b) + " into tens and ones.", mode="nc", th="Fluency")
    if L == 4:
        kind = ri(0, 1)
        if kind == 0:
            n, s = ri(210, 980), ch([24, 28, 32, 45, 48, 52, 55])
            need = -(-n // s)
            if n % s == 0: return None
            return Q(sk, 4, f"{n} students are going on an excursion. Each bus holds {s} students. What is the smallest number of buses needed?", need,
                     [(n // s, "rounded down and left some students behind"), (round(n / s, 1), "gave the calculator answer, not a whole number of buses"), (need + 1, "added an extra bus")],
                     f"{n} ÷ {s} = {n / s:.2f}. {n // s} buses are not enough, so {need} are needed.", "Every student needs a seat.", mode="calc", th="Reasoning", typed=R.random() < .4)
        b = ri(18, 64); c = ch([24, 36, 48, 72, 144, 120])
        return Q(sk, 4, f"A shop orders {b} boxes of pencils. Each box has {c} pencils. How many pencils is that altogether?", nf(b * c),
                 [(nf(b + c), "added"), (nf(b * c - c), "multiplied by one box less"), (nf(b * c + b * 10), "made a multiplying mistake")],
                 f"{b} × {c} = {nf(b * c)}.", "", mode="calc", th="Understanding", typed=R.random() < .5)
    ad, ch_ = ri(18, 39), ri(9, 19); na, nc = ri(2, 4), ri(2, 6); paid = ch([100, 150, 200])
    tot = ad * na + ch_ * nc
    if tot >= paid: return None
    return Q(sk, 5, f"Adult tickets cost ${ad} and child tickets cost ${ch_}. {nm()} buys {na} adult and {nc} child tickets and pays with ${paid}. How much change should they get?",
             f"${paid - tot}", [(f"${tot}", "found the total cost, not the change"), (f"${paid - ad - ch_}", "bought only one of each"), (f"${paid - (ad + ch_) * max(na, nc)}", "used the same number of each ticket")],
             f"Adults: {na} × {ad} = {na * ad}. Children: {nc} × {ch_} = {nc * ch_}. Total {tot}. Change: {paid} - {tot} = ${paid - tot}.", "", steps="Multi-step", mode="calc", th="Problem-solving")

def y7_n11(L):
    sk = "Y7-N-11"
    if L == 1:
        n = ri(1100, 9899); r = ch([100, 1000]); ans = round(n / r) * r
        if n % r == r // 2 or n % r < 3: return None
        return Q(sk, 1, f"What is {nf(n)} rounded to the nearest {nf(r)}?", nf(ans), [(nf(n // r * r if ans != n // r * r else n // r * r + r), "rounded the wrong way"), (nf(round(n / (r // 10)) * (r // 10)), "rounded to the wrong place"), (nf(n // r), "dropped the zeros")],
                 f"Look at the digit after the {nf(r)}s place. {nf(n)} is closer to {nf(ans)}.", "5 or more rounds up.", mode="nc", th="Fluency")
    if L == 2:
        x = round(ri(1001, 9999) / 1000 * ri(1, 9), 3); ans = round(x, 1)
        if abs(x * 100 % 10 - 5) < .01: return None
        return Q(sk, 2, f"What is {x:.3f} rounded to one decimal place?", f"{ans:.1f}", [(f"{math.floor(x * 10) / 10:.1f}" if f"{math.floor(x * 10) / 10:.1f}" != f"{ans:.1f}" else f"{ans + .1:.1f}", "rounded the wrong way"), (f"{round(x, 2):.2f}", "rounded to two decimal places"), (f"{round(x):.0f}", "rounded to a whole number")],
                 f"Look at the hundredths digit of {x:.3f}. It rounds to {ans:.1f}.", "", mode="nc", th="Fluency")
    if L == 3:
        a, b = ri(2, 9) * 10 + ch([-1, 1, 2, -2]), ri(2, 9) * 10 + ch([-1, 1])
        est = round(a, -1) * round(b, -1)
        return Q(sk, 3, f"Which is the best estimate of {a} × {b}?", nf(est), [(nf(est * 10), "added an extra zero"), (nf(round(a, -1) + round(b, -1)), "added the rounded numbers"), (nf(est // 10), "lost a zero")],
                 f"{a} ≈ {round(a, -1)} and {b} ≈ {round(b, -1)}. {round(a, -1)} × {round(b, -1)} = {nf(est)}.", "Round each number to the nearest ten.", mode="nc", th="Reasoning")
    if L == 4:
        a = ri(3, 9) + ch([.9, .1, .2, .8]); b = ri(2, 9) * 10 + ch([.8, 1.2, -.7])
        est = round(a) * round(b, -1)
        return Q(sk, 4, f"Which is the best estimate of {nf(a)} × {nf(b)}?", nf(est), [(nf(est * 10), "added an extra zero"), (nf(round(a) + round(b, -1)), "added instead of multiplying"), (nf(est // 10), "lost a zero")],
                 f"{nf(a)} ≈ {round(a)} and {nf(b)} ≈ {nf(round(b, -1))}. {round(a)} × {nf(round(b, -1))} = {nf(est)}.", "", mode="nc", th="Reasoning")
    p = ch([.48, .52, .26, .24, .74, .76, .49, .51]); n = ri(3, 9) * 100 + ri(-12, 12)
    f = {.48: F(1, 2), .52: F(1, 2), .49: F(1, 2), .51: F(1, 2), .26: F(1, 4), .24: F(1, 4), .74: F(3, 4), .76: F(3, 4)}[p]
    est = round(f * round(n, -2))
    return Q(sk, 5, f"Which is closest to {nf(p)} × {n}?", nf(est), [(nf(est * 10), "put the decimal point in the wrong place"), (nf(round(p * 100) * round(n, -2) // 1000), "used the wrong fraction"), (nf(n - est), "found the other part")],
             f"{nf(p)} is close to {fr(f)}, and {n} is close to {round(n, -2)}. {fr(f)} of {round(n, -2)} = {nf(est)}.", "Which simple fraction is close to " + nf(p) + "?", mode="nc", th="Reasoning")

def y7_n12(L):
    sk = "Y7-N-12"
    if L == 1:
        a, b, c = ri(2, 9), ri(2, 9), ri(2, 9)
        ans = a + b * c
        return Q(sk, 1, f"What is {a} + {b} × {c}?", ans, [((a + b) * c, "worked from left to right"), (a + b + c, "added everything"), (a * b + c, "multiplied the wrong numbers")],
                 f"Multiply first: {b} × {c} = {b * c}. Then {a} + {b * c} = {ans}.", "Multiplication comes before addition.", mode="nc", th="Fluency")
    if L == 2:
        a, b = ri(2, 12), ri(2, 12); c = ch([d for d in range(2, 10) if (a + b) % d == 0] or [1]); d = ri(2, 5)
        if c == 1: return None
        ans = (a + b) // c * d
        wrong1 = a + b / c * d
        return Q(sk, 2, f"What is ({a} + {b}) ÷ {c} × {d}?", ans, [(nf(round(wrong1, 2)), "ignored the brackets"), (nf(round((a + b) / (c * d), 2)), "multiplied before dividing"), (ans + d, "made a working mistake")],
                 f"Brackets first: {a} + {b} = {a + b}. Then left to right: {a + b} ÷ {c} = {(a + b) // c}, × {d} = {ans}.", "Brackets, then × and ÷ from left to right.", mode="nc", th="Fluency")
    if L == 3:
        b = ri(2, 6); c = b * ri(2, 6); a = ri(c // b + 5, 40); d = ri(1, 9)
        ans = a - c // b + d
        return Q(sk, 3, f"What is {a} - {c} ÷ {b} + {d}?", ans, [((a - c) // b + d if (a - c) % b == 0 else ans + 2 * d, "worked from left to right"), (a - c // b - d, "added before subtracting"), (a - (c // b + d) + 2 * d + 1, "made a working mistake")],
                 f"Divide first: {c} ÷ {b} = {c // b}. Then {a} - {c // b} + {d} = {ans}.", "", mode="nc")
    if L == 4:
        a, b, c, d = ri(2, 9), ri(2, 9), ri(2, 9), ri(1, 5)
        exprs = [f"({a} + {b}) × {c} - {d}", f"{a} + {b} × ({c} - {d})", f"{a} + ({b} × {c}) - {d}", f"({a} + {b} × {c}) - {d}"]
        vals = [(a + b) * c - d, a + b * (c - d), a + b * c - d, a + b * c - d]
        target = vals[0]
        if vals.count(target) > 1 or c <= d or vals[1] == target: return None
        return Q(sk, 4, f"Where should the brackets go so that {a} + {b} × {c} - {d} = {target}?", exprs[0],
                 [(exprs[1], f"this equals {vals[1]}"), (exprs[2], f"this equals {vals[2]} (the same as no brackets)"), (f"{a} + {b} × {c} - {d}", f"without brackets this is {vals[2]}")],
                 f"({a} + {b}) × {c} - {d} = {a + b} × {c} - {d} = {(a + b) * c} - {d} = {target}.", "Try working out each one.", mode="nc", th="Reasoning", sort=False)
    a, b, c = ri(2, 6), ri(2, 9), ri(2, 5)
    ans = a * a + b * c
    return Q(sk, 5, f"What is {a}² + {b} × {c}?", ans, [(a * 2 + b * c, "doubled instead of squaring"), ((a * a + b) * c, "added before multiplying"), (a * a * b * c, "multiplied everything")],
             f"{a}² = {a * a}. {b} × {c} = {b * c}. {a * a} + {b * c} = {ans}.", "Square first, then multiply, then add.", mode="nc")

def y7_n13(L):
    sk = "Y7-N-13"
    if L == 1:
        n = ri(3, 8); p = ri(150, 695) / 100; p = round(p * 20) / 20; tot = round(n * p, 2)
        item = ch(["pies", "drinks", "notebooks", "muffins", "pens"])
        return Q(sk, 1, f"{n} {item} cost {money(tot)} altogether. How much does one cost?", money(p), [(money(tot - n), "subtracted the number of items"), (money(tot / (n + 1)), "divided by the wrong number"), (money(p + .1), "made a division mistake")],
                 f"{money(tot)} ÷ {n} = {money(p)}.", "", mode="calc", th="Understanding", typed=R.random() < .3)
    if L in (2, 3):
        n = ri(2, 5); p = round(ri(185, 990) / 5) * 5 / 100; paid = ch([20, 50]) if n * p < 20 else 50
        tot = round(n * p, 2)
        if tot >= paid: return None
        item = ch(["sandwiches", "smoothies", "books", "tickets", "bags of chips"])
        return Q(sk, L, f"{nm()} buys {n} {item} at {money(p)} each and pays with a ${paid} note. How much change is given?", money(paid - tot),
                 [(money(tot), "found the total cost, not the change"), (money(paid - p), "paid for only one"), (money(paid - tot + 1), "made a subtraction mistake")],
                 f"Cost: {n} × {money(p)} = {money(tot)}. Change: ${paid} - {money(tot)} = {money(paid - tot)}.", "", steps="Multi-step", mode="calc", th="Problem-solving")
    if L == 4:
        base = ri(45, 95) / 10  # $ per kg
        sizes = R.sample([(500, "500 g"), (750, "750 g"), (1000, "1 kg"), (2000, "2 kg"), (1500, "1.5 kg"), (250, "250 g")], 4)
        best = ri(0, 3); prices = []
        for i, (g, lab) in enumerate(sizes):
            f = .85 if i == best else R.uniform(.95, 1.2)
            prices.append(round(base * g / 1000 * f, 2))
        unit = [p / g * 1000 for p, (g, _) in zip(prices, sizes)]
        if sorted(unit)[0] * 1.04 > sorted(unit)[1]: return None
        b = min(range(4), key=lambda i: unit[i])
        opts = [f"{lab} for {money(p)}" for p, (g, lab) in zip(prices, sizes)]
        cheapest = min(range(4), key=lambda i: prices[i])
        w = [(opts[i], "chose the lowest price, not the lowest price per kilogram" if i == cheapest else "did not compare the price per kilogram") for i in range(4) if i != b]
        return Q(sk, 4, f"{ch(['Rice', 'Flour', 'Oats', 'Pasta', 'Sugar'])} is sold in these sizes. Which is the best buy?", opts[b], w,
                 "Price per kg: " + "; ".join(f"{lab}: {money(u)}" for u, (g, lab) in zip(unit, sizes)) + f". The lowest is {sizes[b][1]}.",
                 "Work out the cost of 1 kg for each.", steps="Multi-step", mode="calc", th="Reasoning", sort=False)
    rate = ri(1650, 2490) / 100; h = ch([4.5, 5.5, 6.5, 7.5, 3.5]); d = ri(3, 5); tot = round(rate * h * d, 2)
    return Q(sk, 5, f"{nm()} earns {money(rate)} an hour. They work {nf(h)} hours a day for {d} days. How much do they earn altogether?", money(tot),
             [(money(rate * h), "found the pay for one day"), (money(rate * (h + d)), "added the hours and days"), (money(rate * int(h) * d), "left out the half hours")],
             f"Hours: {nf(h)} × {d} = {nf(h * d)}. Pay: {nf(h * d)} × {money(rate)} = {money(tot)}.", "", steps="Multi-step", mode="calc", th="Problem-solving", typed=R.random() < .3)

def y7_n14(L):
    sk = "Y7-N-14"
    if L == 1:
        a, b = ri(2, 5), ri(2, 7); k = ri(3, 8)
        if a == b: return None
        return Q(sk, 1, f"A drink uses {a} cups of juice for every {b} cups of water. How many cups of water are needed for {a * k} cups of juice?", b * k,
                 [(a * k + b - a, "added the difference instead of multiplying"), (a * k, "used the juice amount"), (b * k + b, "multiplied by the wrong number")],
                 f"{a * k} is {k} times {a}, so water = {k} × {b} = {b * k}.", "", mode="any", th="Understanding", typed=R.random() < .4)
    if L in (2, 3):
        a, b = R.sample(range(1, 8), 2); k = ri(4, 20); tot = (a + b) * k
        big = max(a, b) * k
        return Q(sk, L, f"{nm()} and {nm()} share ${tot} in the ratio {a}:{b}. How much is the larger share?", f"${big}",
                 [(f"${min(a, b) * k}", "found the smaller share"), (f"${tot // 2}", "shared equally"), (f"${tot * max(a, b) // (a * b) if (tot * max(a, b)) % (a * b) == 0 else big + k}", "divided by the wrong total")],
                 f"Total parts {a} + {b} = {a + b}. One part = {tot} ÷ {a + b} = {k}. Larger share = {max(a, b)} × {k} = ${big}.", "Add the parts first.", steps="Multi-step", mode="any", th="Problem-solving")
    if L == 4:
        h1 = ri(2, 4); sp = ri(55, 95); h2 = h1 + ri(1, 3)
        return Q(sk, 4, f"A car travels {sp * h1} km in {h1} hours. At the same speed, how far will it travel in {h2} hours?", f"{sp * h2} km",
                 [(f"{sp * h1 + h2} km", "added the hours"), (f"{sp} km", "found the distance for 1 hour"), (f"{sp * h1 * h2} km", "multiplied by the hours without finding 1 hour first")],
                 f"In 1 hour: {sp * h1} ÷ {h1} = {sp} km. In {h2} hours: {sp} × {h2} = {sp * h2} km.", "Find the distance for 1 hour.", steps="Multi-step", mode="calc", th="Problem-solving")
    p1 = ch([4, 6, 8]); p2 = ch([10, 12, 15, 18, 5]); g = ri(3, 9) * 25 * (p1 // 2)
    if p2 == p1 or g * p2 % p1: return None
    ans = g * p2 // p1
    item = ch(["flour", "rice", "pasta", "sugar"])
    return Q(sk, 5, f"A recipe for {p1} people uses {g} g of {item}. How much {item} is needed for {p2} people?", f"{nf(ans)} g",
             [(f"{nf(g + p2 - p1)} g", "added the extra people"), (f"{nf(g * p2)} g", "multiplied without dividing"), (f"{nf(g / p1)} g", "found the amount for one person")],
             f"For 1 person: {g} ÷ {p1} = {nf(g / p1)} g. For {p2} people: {nf(g / p1)} × {p2} = {nf(ans)} g.", "Find the amount for 1 person.", steps="Multi-step", mode="calc", th="Problem-solving")

def matchstick_svg(n, kind):
    """kind: 'sq' squares in a row, 'tri' triangles in a row."""
    b = []; S = 40; ox, oy = 14, 14
    for i in range(n):
        x = ox + i * S
        if kind == "sq":
            b += [line(x, oy, x + S, oy, TEAL, 5), line(x, oy + S, x + S, oy + S, TEAL, 5), line(x, oy, x, oy + S, TEAL, 5), line(x + S, oy, x + S, oy + S, TEAL, 5)]
        else:
            if i % 2 == 0: b += [line(x / 1, oy + S, x + S, oy + S, TEAL, 5)] if False else []
    if kind == "tri":
        b = []
        for i in range(n):
            x = ox + i * S / 2 * 2 / 2 * 1
        pts_top = []
        for i in range(n):
            x0 = ox + (i // 2) * S
            if i % 2 == 0:
                A, B, C = (x0, oy + S), (x0 + S, oy + S), (x0 + S / 2, oy)
            else:
                A, B, C = (x0 + S / 2, oy), (x0 + S * 1.5, oy), (x0 + S, oy + S)
            b += [line(*A, *B, TEAL, 5), line(*B, *C, TEAL, 5), line(*C, *A, TEAL, 5)]
    W = ox * 2 + (n * S if kind == "sq" else (n + 1) // 2 * S + S / 2)
    return svg(W, S + 2 * oy, "".join(b), f"Pattern {n} made of matchsticks")

def y7_a01(L):
    sk = "Y7-A-01"
    if L == 1:
        a, d = ri(3, 30), ri(4, 13); seq = [a + d * i for i in range(5)]
        return Q(sk, 1, f"What is the next number in this pattern? {', '.join(map(str, seq[:4]))}, ...", seq[4],
                 [(seq[3] + d - 1, "added one less"), (seq[3] + d + 1, "added one more"), (seq[3] * 2 - seq[0], "used the wrong difference")],
                 f"The pattern goes up by {d} each time. {seq[3]} + {d} = {seq[4]}.", "Find the difference between terms.", mode="any", th="Fluency", typed=R.random() < .4)
    if L == 2:
        m, c = ri(2, 6), ri(1, 9); xs = [1, 2, 3, 4]; X = ri(10, 25)
        pic = table_svg(["Input", *map(str, xs)], [["Output", *[str(m * x + c) for x in xs]]], "Input and output table")
        return Q(sk, 2, f"The table follows a rule. What is the output when the input is {X}?", m * X + c,
                 [(m * X, "left out the + " + str(c)), (m * xs[-1] + c + (X - xs[-1]), "added 1 for each step instead of " + str(m)), ((m + c) * X, "multiplied by the first output")],
                 f"The rule is output = {m} × input + {c}. {m} × {X} + {c} = {m * X + c}.", "How much does the output go up when the input goes up by 1?",
                 mode="any", th="Reasoning", dg="Input and output table", pic=pic, typed=R.random() < .4)
    if L == 3:
        kind = ch(["sq", "tri"]); N = ri(12, 30)
        f = (lambda n: 3 * n + 1) if kind == "sq" else (lambda n: 2 * n + 1)
        pic = "".join([])
        shape = "squares" if kind == "sq" else "triangles"
        pic = matchstick_svg(3, kind)
        return Q(sk, 3, f"Matchsticks are used to make a row of {shape}. The picture shows 3 {shape}, which use {f(3)} matchsticks. How many matchsticks are needed for {N} {shape}?",
                 f(N), [(f(3) * N // 3 if f(3) * N % 3 == 0 else f(N) + 3, "scaled up the 3-shape count"), ((4 if kind == 'sq' else 3) * N, "counted every shape separately"), (f(N) - 1, "forgot the first stick")],
                 f"The first {shape[:-1]} uses {f(1)} sticks, then each new one adds {3 if kind == 'sq' else 2}. {f(1)} + {3 if kind == 'sq' else 2} × {N - 1} = {f(N)}.",
                 "How many sticks does each new shape add?", steps="Multi-step", mode="any", th="Reasoning", dg="Matchstick pattern", pic=pic, typed=R.random() < .4)
    if L == 4:
        m, c = ri(2, 7), ri(-5, 9); xs = [1, 2, 3, 4, 5]
        if c == 0: return None
        ys = [m * x + c for x in xs]
        rule = lambda mm, cc: f"y = {'' if mm == 1 else mm}x {'+' if cc >= 0 else '-'} {abs(cc)}"
        pic = table_svg(["x", *map(str, xs)], [["y", *map(str, ys)]], "Table of x and y values")
        return Q(sk, 4, "Which rule matches the table?", rule(m, c), [(rule(1, ys[0] - 1), "only checked the first pair"), (rule(m, c + m), "checked only that y goes up by " + str(m)), (f"y = x + {m}", "used the difference as the number added")],
                 f"y goes up by {m} each time, so y = {m}x + c. When x = 1, y = {ys[0]}, so c = {c}. Rule: {rule(m, c)}.", "Check the rule works for every column.", mode="any", th="Reasoning", sort=False, dg="Table of x and y values", pic=pic)
    a, d = ri(2, 9), ri(3, 8); n = ri(15, 40); v = a + d * (n - 1)
    return Q(sk, 5, f"A pattern starts {a}, {a + d}, {a + 2 * d}, {a + 3 * d}, ... Which term number has the value {v}?", n,
             [(v // d, "divided the value by the difference"), (n + 1, "counted one too many"), (n - 1, "forgot the first term")],
             f"Term n = {a} + {d} × (n - 1). {v} - {a} = {v - a}, {v - a} ÷ {d} = {n - 1}, so n = {n}.", "How many jumps of " + str(d) + " from the first term?", steps="Multi-step", mode="any", th="Problem-solving", typed=True)

def y7_a02(L):
    sk = "Y7-A-02"
    x = ri(6, 49)
    if L == 1:
        b = ri(12, 60)
        return Q(sk, 1, f"What number goes in the box? □ + {b} = {x + b}", x, [(x + 2 * b, "added instead of subtracting"), (x + 10, "made a subtraction mistake"), (x - 1, "made a subtraction mistake")],
                 f"□ = {x + b} - {b} = {x}.", "Use the opposite operation.", mode="nc", th="Fluency", typed=R.random() < .5)
    if L == 2:
        a = ri(3, 9); x = ri(12, 30)
        return Q(sk, 2, f"What number goes in the box? {a} × □ = {a * x}", x, [(a * x - a, "subtracted instead of dividing"), (a * x * a, "multiplied instead of dividing"), (x + 1, "made a division mistake")],
                 f"□ = {a * x} ÷ {a} = {x}.", "", mode="nc", th="Fluency", typed=R.random() < .5)
    if L == 3:
        a, b = ri(3, 8), ri(2, 15); x = ri(4, 15)
        return Q(sk, 3, f"What number goes in the box? {a} × □ + {b} = {a * x + b}", x, [((a * x + b) // a if (a * x + b) % a == 0 else x + 1, "divided before subtracting"), (a * x, "only subtracted"), (x + b, "added instead of subtracting")],
                 f"Subtract {b}: {a} × □ = {a * x}. Divide by {a}: □ = {x}.", "Undo the steps in reverse order.", steps="Multi-step", mode="nc", th="Reasoning", typed=R.random() < .5)
    if L == 4:
        a, b = ri(3, 9), ri(2, 9); x = ri(b + 2, 20)
        return Q(sk, 4, f"What number goes in the box? (□ - {b}) × {a} = {(x - b) * a}", x, [(x - b, "forgot to undo the subtraction"), (x - 2 * b, "subtracted instead of adding"), ((x - b) * a - b, "did the steps in the wrong order")],
                 f"Divide by {a}: □ - {b} = {x - b}. Add {b}: □ = {x}.", "", steps="Multi-step", mode="nc", th="Reasoning", typed=R.random() < .5)
    m, s = ch([2, 3, 4]), ri(3, 12); x = ri(8, 25); r = m * x - s
    word = {2: "double it", 3: "multiply it by 3", 4: "multiply it by 4"}[m]
    return Q(sk, 5, f"{nm()} thinks of a number. They {word} and then subtract {s}. The answer is {r}. What number did they think of?", x,
             [((r - s) // m if (r - s) % m == 0 else x - 2, "subtracted instead of adding back"), (r // m if r % m == 0 else x + 2, "forgot to add back " + str(s)), (r + s, "forgot to divide")],
             f"Work backwards: {r} + {s} = {r + s}, then {r + s} ÷ {m} = {x}.", "Work backwards.", steps="Multi-step", mode="nc", th="Problem-solving", typed=True)

def y7_a03(L):
    sk = "Y7-A-03"
    if L in (1, 2):
        a, b = ri(2, 9), ri(1, 15); n = ri(3, 12)
        return Q(sk, L, f"If n = {n}, what is the value of {a}n - {b}?" if L == 2 else f"If n = {n}, what is the value of {a}n + {b}?",
                 a * n - b if L == 2 else a * n + b,
                 [(int(f"{a}{n}") - b if L == 2 else int(f"{a}{n}") + b, f"wrote {a}n as the digits {a}{n}"), (a + n - b if L == 2 else a + n + b, "added a and n"), ((a * n + b) if L == 2 else (a * n - b), "used the wrong sign")],
                 f"{a}n means {a} × n = {a} × {n} = {a * n}. Then {'-' if L == 2 else '+'} {b} gives {a * n - b if L == 2 else a * n + b}.", f"{a}n means {a} × n.", mode="any", th="Fluency")
    if L == 3:
        p, c = ri(2, 6), ri(3, 9); it, ex_ = ch([("pens", "a ruler"), ("stickers", "an album"), ("tickets", "a program"), ("cupcakes", "a box")])
        return Q(sk, 3, f"{it.capitalize()} cost ${p} each and {ex_} costs ${c}. Which expression gives the total cost, in dollars, of n {it} and {ex_}?",
                 f"{p}n + {c}", [(f"{c}n + {p}", "swapped the prices"), (f"{p + c}n", "added the prices together"), (f"{p}(n + {c})", "multiplied the extra cost too")],
                 f"Each of the n {it} costs ${p}, which is {p}n. Add ${c} for {ex_}: {p}n + {c}.", "", mode="any", th="Understanding", sort=False)
    if L == 4:
        l = ri(5, 15) + ch([.5, 0, .25]); w = ri(2, 9) + ch([.5, 0])
        P = 2 * (l + w)
        return Q(sk, 4, f"The perimeter of a rectangle is P = 2(l + w). What is P when l = {nf(l)} and w = {nf(w)}?", nf(P),
                 [(nf(2 * l + w), "doubled only l"), (nf(l + w), "forgot to double"), (nf(2 * l * w), "multiplied l and w")],
                 f"P = 2 × ({nf(l)} + {nf(w)}) = 2 × {nf(l + w)} = {nf(P)}.", "Brackets first.", mode="calc", th="Fluency", typed=R.random() < .4)
    a, b = ri(2, 6), ri(2, 9)
    return Q(sk, 5, f"Which expression is equal to {a}(x + {b})?", f"{a}x + {a * b}", [(f"{a}x + {b}", "only multiplied the x"), (f"x + {a * b}", "only multiplied the number"), (f"{a + b}x", "added the numbers")],
             f"Multiply each term inside the brackets by {a}: {a} × x + {a} × {b} = {a}x + {a * b}.", "Multiply everything inside the brackets.", mode="any", th="Understanding", sort=False)

# ---------------- Year 7 measurement ----------------
CONV = [("m", "cm", 100), ("km", "m", 1000), ("kg", "g", 1000), ("L", "mL", 1000), ("cm", "mm", 10), ("t", "kg", 1000)]
def y7_m01(L):
    sk = "Y7-M-01"
    big, small, k = ch(CONV)
    if L == 1:
        x = ri(2, 9) + ch([.5, .25, .75, .2])
        return Q(sk, 1, f"How many {small} are in {nf(x)} {big}?", nf(round(x * k, 3)), [(nf(round(x * k / 10, 3)), "used too few zeros"), (nf(round(x * k * 10, 3)), "used too many zeros"), (nf(x / k), "divided instead of multiplying")],
                 f"1 {big} = {nf(k)} {small}. {nf(x)} × {nf(k)} = {nf(round(x * k, 3))} {small}.", "", mode="nc", th="Fluency", typed=R.random() < .4)
    if L == 2:
        y = ri(1050, 9950) if k == 1000 else ri(105, 995) if k == 100 else ri(15, 95)
        return Q(sk, 2, f"What is {nf(y)} {small} in {big}?", nf(y / k), [(nf(y / k * 10), "moved the decimal point too few places"), (nf(y / k / 10), "moved the decimal point too many places"), (nf(y * k), "multiplied instead of dividing")],
                 f"Divide by {nf(k)}: {nf(y)} ÷ {nf(k)} = {nf(y / k)} {big}.", f"1 {big} = {nf(k)} {small}.", mode="nc", th="Fluency")
    if L == 3:
        x = ri(2, 9) / 10 + ri(0, 3); ans = round(x * k)
        return Q(sk, 3, f"Which is the same as {nf(x)} {big}?", f"{nf(ans)} {small}", [(f"{nf(ans // 10)} {small}", "used too few zeros"), (f"{nf(ans * 10)} {small}", "used too many zeros"), (f"{nf(ans // 100 if k == 1000 else ans * 100)} {small}", "used the wrong conversion")],
                 f"{nf(x)} × {nf(k)} = {nf(ans)} {small}.", "", mode="nc")
    if L == 4:
        base = ri(11, 19) * 100  # metres
        opts = [(f"{nf(base / 1000)} km", base), (f"{nf(base + 50)} m", base + 50), (f"{nf((base - 70) * 100)} cm", base - 70), (f"{nf((base + 120) / 1000)} km", base + 120)]
        mx = max(opts, key=lambda o: o[1])
        w = [(o[0], "did not change all to the same unit") for o in opts if o is not mx]
        return Q(sk, 4, "Which distance is the longest?", mx[0], w, "In metres: " + ", ".join(f"{o[0]} = {nf(o[1])} m" for o in opts) + f". The longest is {mx[0]}.",
                 "Change them all to metres.", mode="any", th="Reasoning", sort=False)
    jug = ch([1.5, 2, 2.5, 3]); cup = ch([200, 250, 300]); n = ri(2, 4)
    tot = jug * 1000 * n
    if tot % cup: return None
    return Q(sk, 5, f"A jug holds {nf(jug)} L of water. How many {cup} mL cups can be filled from {n} full jugs?", int(tot // cup),
             [(int(jug * 1000 // cup), "used only one jug"), (int(jug * n * 100 // cup) or 1, "changed litres to mL wrongly"), (int(tot // cup) + n, "added the jugs")],
             f"{n} × {nf(jug)} L = {nf(jug * n)} L = {nf(tot)} mL. {nf(tot)} ÷ {cup} = {int(tot // cup)}.", "Change litres to millilitres first.", steps="Multi-step", mode="any", th="Problem-solving", typed=R.random() < .5)

def rect_pic(l, w, ul="cm", label=None):
    sc = min(260 / l, 150 / w); W, H = l * sc, w * sc; ox, oy = 40, 20
    b = [rect(ox, oy, W, H, TL, INK, 2.5), text(ox + W / 2, oy + H + 24, f"{nf(l)} {ul}", 15, weight=700), text(ox + W + 12, oy + H / 2 + 5, f"{nf(w)} {ul}", 15, 'start', 700)]
    return svg(ox + W + 80, oy + H + 40, "".join(b), label or f"Rectangle {nf(l)} {ul} by {nf(w)} {ul}")

def lshape_pic(A, B, a, b, u="m"):
    """L shape: full width A, full height B, cut-out a (width) by b (height) from top-right."""
    sc = min(260 / A, 180 / B); ox, oy = 50, 24
    X = lambda x: ox + x * sc; Y = lambda y: oy + y * sc
    pts = [(0, 0), (A - a, 0), (A - a, b), (A, b), (A, B), (0, B)]
    bb = [poly([(X(x), Y(y)) for x, y in pts], TL, INK, 2.5)]
    bb += [text(X(A / 2), Y(B) + 22, f"{nf(A)} {u}", 15, weight=700), text(X(0) - 8, Y(B / 2) + 5, f"{nf(B)} {u}", 15, 'end', 700),
           text(X((A - a) / 2), Y(0) - 8, f"{nf(A - a)} {u}", 15, weight=700), text(X(A) + 8, Y((b + B) / 2) + 5, f"{nf(B - b)} {u}", 15, 'start', 700)]
    return svg(X(A) + 70, Y(B) + 36, "".join(bb), f"L-shape {nf(A)} by {nf(B)} with a {nf(a)} by {nf(b)} corner removed")

def y7_m02(L):
    sk = "Y7-M-02"
    if L == 1:
        l, w = ri(6, 15), ri(3, 9)
        return Q(sk, 1, f"What is the area of this rectangle?", f"{l * w} cm²", [(f"{2 * (l + w)} cm²", "found the perimeter"), (f"{l + w} cm²", "added the sides"), (f"{l * w * 2} cm²", "doubled the area")],
                 f"Area = length × width = {l} × {w} = {l * w} cm².", "", mode="any", th="Fluency", dg="Rectangle with side lengths", pic=rect_pic(l, w))
    if L == 2:
        l, w = ri(5, 20) + ch([0, .5]), ri(2, 9)
        return Q(sk, 2, f"A rectangular garden is {nf(l)} m long and {w} m wide. What is its perimeter?", f"{nf(2 * (l + w))} m",
                 [(f"{nf(l * w)} m", "found the area"), (f"{nf(l + w)} m", "added only two sides"), (f"{nf(2 * l + w)} m", "missed one side")],
                 f"Perimeter = {nf(l)} + {w} + {nf(l)} + {w} = {nf(2 * (l + w))} m.", "Add all four sides.", mode="any", th="Fluency")
    if L == 3:
        b_, h = ri(4, 16), ri(3, 12)
        if b_ * h % 2: h += 1
        A, B, C = (40, 190), (40 + b_ * 14, 190), (40 + ri(0, b_) * 14, 190 - h * 12)
        pic = svg(max(A[0], B[0], C[0]) + 70, 230, poly([A, B, C], TL, INK, 2.5) + line(C[0], C[1], C[0], 190, INK, 1.5, "6 4") +
                  text((A[0] + B[0]) / 2, 214, f"{b_} cm", 15, weight=700) + text(C[0] + 8, (C[1] + 190) / 2, f"{h} cm", 15, 'start', 700), f"Triangle with base {b_} cm and height {h} cm")
        return Q(sk, 3, "What is the area of this triangle?", f"{b_ * h // 2} cm²", [(f"{b_ * h} cm²", "forgot to halve"), (f"{b_ + h} cm²", "added base and height"), (f"{b_ * h // 4} cm²", "halved twice")],
                 f"Area = ½ × base × height = ½ × {b_} × {h} = {b_ * h // 2} cm².", "A triangle is half a rectangle.", mode="any", dg="Triangle with base and height", pic=pic)
    if L == 4:
        A, B = ri(8, 16), ri(7, 14); a, b = ri(2, A - 4), ri(2, B - 3)
        area = A * B - a * b
        return Q(sk, 4, "What is the area of this shape? All corners are right angles.", f"{area} m²",
                 [(f"{A * B} m²", "did not remove the missing corner"), (f"{2 * (A + B)} m²", "found the perimeter"), (f"{A * B - a * b - (A - a)} m²" if (A - a) != 0 else f"{area + 1} m²", "made a mistake splitting the shape")],
                 f"Big rectangle {A} × {B} = {A * B}. Missing corner {a} × {b} = {a * b}. Area = {A * B} - {a * b} = {area} m².", "Split it into rectangles, or take away the missing corner.",
                 steps="Multi-step", mode="any", th="Problem-solving", dg="L-shape with side lengths", pic=lshape_pic(A, B, a, b), typed=R.random() < .4)
    s = ri(4, 12)
    if R.random() < .5:
        return Q(sk, 5, f"A square has a perimeter of {4 * s} cm. What is its area?", f"{s * s} cm²", [(f"{4 * s} cm²", "gave the perimeter"), (f"{(4 * s) ** 2} cm²", "squared the perimeter"), (f"{2 * s * s} cm²", "doubled the area")],
                 f"Each side = {4 * s} ÷ 4 = {s} cm. Area = {s} × {s} = {s * s} cm².", "Find the side length first.", steps="Multi-step", mode="any", th="Problem-solving")
    l = ri(6, 14); w = ri(2, l - 1)
    return Q(sk, 5, f"A rectangle has an area of {l * w} cm². Its length is {l} cm. What is its perimeter?", f"{2 * (l + w)} cm",
             [(f"{w} cm", "found the width only"), (f"{l + w} cm", "added only two sides"), (f"{l * w} cm", "gave the area")],
             f"Width = {l * w} ÷ {l} = {w} cm. Perimeter = 2 × ({l} + {w}) = {2 * (l + w)} cm.", "Find the width first.", steps="Multi-step", mode="any", th="Problem-solving")

def box_pic(l, w, h, unit="cm", cubes=False):
    s = min(22, 220 / (l + w * .5)); dx, dy = w * s * .5, w * s * .4
    ox, oy = 70, 20 + dy
    X0, Y0 = ox, oy + h * s
    front = [(X0, Y0), (X0 + l * s, Y0), (X0 + l * s, Y0 - h * s), (X0, Y0 - h * s)]
    top = [(X0, Y0 - h * s), (X0 + l * s, Y0 - h * s), (X0 + l * s + dx, Y0 - h * s - dy), (X0 + dx, Y0 - h * s - dy)]
    side = [(X0 + l * s, Y0), (X0 + l * s + dx, Y0 - dy), (X0 + l * s + dx, Y0 - h * s - dy), (X0 + l * s, Y0 - h * s)]
    b = [poly(front, TL, INK, 2), poly(top, YLL, INK, 2), poly(side, "#b9dcd8", INK, 2)]
    if cubes:
        for i in range(1, l): b.append(line(X0 + i * s, Y0, X0 + i * s, Y0 - h * s, INK, 1)); b.append(line(X0 + i * s, Y0 - h * s, X0 + i * s + dx, Y0 - h * s - dy, INK, 1))
        for j in range(1, h): b.append(line(X0, Y0 - j * s, X0 + l * s, Y0 - j * s, INK, 1)); b.append(line(X0 + l * s, Y0 - j * s, X0 + l * s + dx, Y0 - j * s - dy, INK, 1))
        for k in range(1, w):
            fx, fy = dx * k / w, dy * k / w
            b.append(line(X0 + fx, Y0 - h * s - fy, X0 + l * s + fx, Y0 - h * s - fy, INK, 1)); b.append(line(X0 + l * s + fx, Y0 - fy, X0 + l * s + fx, Y0 - h * s - fy, INK, 1))
    else:
        b += [text(X0 + l * s / 2, Y0 + 22, f"{nf(l)} {unit}", 15, weight=700), text(X0 + l * s + dx / 2 + 14, Y0 - dy / 2 + 14, f"{nf(w)} {unit}", 15, 'start', 700),
              text(X0 - 8, Y0 - h * s / 2 + 5, f"{nf(h)} {unit}", 15, 'end', 700)]
    return svg(X0 + l * s + dx + 80, Y0 + 34, "".join(b), f"Rectangular prism {nf(l)} by {nf(w)} by {nf(h)}" + (" made of cubes" if cubes else ""))

def y7_m03(L):
    sk = "Y7-M-03"
    if L == 1:
        l, w, h = ri(3, 6), ri(2, 4), ri(2, 4)
        return Q(sk, 1, "This rectangular prism is made of 1 cm cubes. How many cubes are in it?", l * w * h,
                 [(l * h + w * h + l * w, "counted only the cubes you can see"), (l + w + h, "added the edge lengths"), (l * h, "counted only the front face")],
                 f"{l} × {w} = {l * w} cubes in each layer, and there are {h} layers. {l * w} × {h} = {l * w * h}.", "Count one layer, then the layers.",
                 mode="any", th="Understanding", dg="Prism made of cubes", pic=box_pic(l, w, h, cubes=True), typed=R.random() < .4)
    if L == 2:
        l, w, h = ri(4, 15), ri(2, 8), ri(2, 9)
        return Q(sk, 2, "What is the volume of this rectangular prism?", f"{l * w * h} cm³", [(f"{l + w + h} cm³", "added the lengths"), (f"{l * w} cm³", "found the area of the base only"), (f"{2 * (l * w + l * h + w * h)} cm³", "found the surface area")],
                 f"Volume = {l} × {w} × {h} = {l * w * h} cm³.", "Volume = length × width × height.", mode="any", th="Fluency", dg="Rectangular prism with dimensions", pic=box_pic(l, w, h))
    if L == 3:
        l, w, h = ri(3, 8) * 10, ri(2, 6) * 10, ri(2, 5) * 10
        v = l * w * h
        return Q(sk, 3, f"A fish tank is {l} cm long, {w} cm wide and {h} cm high. How many litres of water does it hold when full? (1 litre = 1000 cm³)", f"{nf(v / 1000)} L",
                 [(f"{nf(v)} L", "did not change cm³ to litres"), (f"{nf(v / 100)} L", "divided by 100"), (f"{nf((l + w + h) / 10)} L", "added the lengths")],
                 f"Volume = {l} × {w} × {h} = {nf(v)} cm³. {nf(v)} ÷ 1000 = {nf(v / 1000)} L.", "1000 cm³ = 1 L.", steps="Multi-step", mode="calc", th="Problem-solving")
    if L == 4:
        l, w, h = ri(5, 12), ri(3, 8), ri(2, 9)
        return Q(sk, 4, f"A box has a volume of {l * w * h} cm³. It is {l} cm long and {w} cm wide. How high is it?", f"{h} cm",
                 [(f"{l * w * h // l} cm", "divided by the length only"), (f"{l * w * h - l - w} cm", "subtracted"), (f"{l * w} cm", "found the base area")],
                 f"Base area = {l} × {w} = {l * w} cm². Height = {l * w * h} ÷ {l * w} = {h} cm.", "Volume ÷ base area.", steps="Multi-step", mode="any", th="Reasoning", typed=R.random() < .4)
    c = ri(2, 4); l, w, h = c * ri(2, 4), c * ri(2, 3), c * ri(1, 3)
    n = (l // c) * (w // c) * (h // c)
    return Q(sk, 5, f"How many cubes with {c} cm edges fit exactly in a box {l} cm long, {w} cm wide and {h} cm high?", n,
             [(l * w * h, "used 1 cm cubes"), (l * w * h // c, "divided the volume by the edge length"), (n * c, "made a mistake with the layers")],
             f"Along each edge: {l // c}, {w // c} and {h // c} cubes. {l // c} × {w // c} × {h // c} = {n}.", "How many cubes fit along each edge?", steps="Multi-step", mode="any", th="Problem-solving", typed=R.random() < .4)

def t12(m):
    h, mm = divmod(m % 1440, 60); s = "am" if h < 12 else "pm"; h12 = h % 12 or 12
    return f"{h12}:{mm:02d} {s}"
def t24(m):
    h, mm = divmod(m % 1440, 60); return f"{h:02d}:{mm:02d}"
def dur(m):
    h, mm = divmod(m, 60)
    return " ".join(x for x in ((f"{h} h" if h else ""), (f"{mm} min" if mm else "")) if x) or "0 min"

def y7_m04(L):
    sk = "Y7-M-04"
    if L == 1:
        m = ri(13 * 60, 23 * 60 + 59)
        if m % 5: m -= m % 5
        h, mm = divmod(m, 60)
        return Q(sk, 1, f"What time is {t24(m)} in 12-hour time?", t12(m), [(f"{h}:{mm:02d} pm", "added pm without changing the hour"), (f"{h - 10}:{mm:02d} pm" if h - 10 > 0 else f"{h - 2}:{mm:02d} pm", "subtracted 10 instead of 12"), (f"{h - 12}:{mm:02d} am", "used am instead of pm")],
                 f"Subtract 12 from the hour: {h} - 12 = {h - 12}. It is {t12(m)}.", "", mode="any", th="Fluency", sort=False)
    if L == 2:
        s = ri(7 * 12, 11 * 12) * 5; d = ri(20, 70) * 5; e = s + d
        return Q(sk, 2, f"A school excursion left at {t12(s)} and returned at {t12(e)}. How long did it last?", dur(d),
                 [(dur(d + 40) if (e % 60) < (s % 60) else dur(d - 40 if d > 60 else d + 60), "subtracted the times like ordinary numbers"), (dur(d + 60), "counted an extra hour"), (dur(d - 5), "miscounted the minutes")],
                 f"From {t12(s)} to {t12(e)} is {dur(d)}.", "Count on to the next hour, then whole hours, then minutes.", mode="any", sort=False)
    if L == 3:
        s = ri(6 * 60, 20 * 60); s -= s % 1; d = ri(45, 190)
        e = s + d
        return Q(sk, 3, f"A train leaves at {t24(s)} and the trip takes {dur(d)}. What time does it arrive? (24-hour time)", t24(e),
                 [(t24(e - 40) if (s % 60 + d % 60) >= 60 else t24(e + 40), "added the minutes as if there were 100 in an hour"), (t24(e - 60), "left out an hour"), (t24(e + 60), "added an extra hour")],
                 f"{t24(s)} + {dur(d)} = {t24(e)}.", "60 minutes make 1 hour.", mode="any", sort=False)
    if L == 4:
        e = ri(19 * 12, 23 * 12) * 5; d = ri(18, 34) * 5; s = e - d
        return Q(sk, 4, f"A movie runs for {dur(d)} and finishes at {t12(e)}. What time did it start?", t12(s),
                 [(t12(e + d), "added instead of subtracting"), (t12(s + 40), "subtracted the minutes as if there were 100 in an hour") if e % 60 < d % 60 else (t12(s + 10), "miscounted the minutes"), (t12(s - 60), "took away an extra hour")],
                 f"{t12(e)} take away {dur(d)} is {t12(s)}.", "Count back the hours, then the minutes.", mode="any", sort=False, th="Reasoning")
    h = ch([1.5, 2.5, 3.25, 0.75, 4.5]); ans = int(h * 3600)
    return Q(sk, 5, f"How many seconds are in {nf(h)} hours?", nf(ans), [(nf(h * 60), "found minutes, not seconds"), (nf(int(h) * 3600 + int((h % 1) * 100) * 60), f"read {nf(h)} hours as {int(h)} h {int(round((h % 1) * 100))} min"), (nf(h * 100 * 60), "used 100 minutes in an hour")],
             f"{nf(h)} × 60 = {nf(h * 60)} minutes. {nf(h * 60)} × 60 = {nf(ans)} seconds.", "", steps="Multi-step", mode="calc", th="Problem-solving", typed=R.random() < .4)

def angle_line_pic(a):
    cx, cy = 160, 150
    b = [line(20, cy, 300, cy, INK, 3), line(cx, cy, *ray(cx, cy, 180 - a, 120), INK, 3),
         arc(cx, cy, 34, 180 - a, 180), arc(cx, cy, 28, 0, 180 - a, YL),
         angle_label(cx, cy, 180 - a, 180, 56, f"{a}°"), angle_label(cx, cy, 0, 180 - a, 52, "x")]
    return svg(320, 180, "".join(b), f"Two angles on a straight line, one is {a} degrees")

def tri_angles_pic(a, b_, lab_c="x"):
    """Triangle with base angles a (left) and b_ (right), drawn to scale and fitted in the box."""
    ta, tb = math.tan(math.radians(a)), math.tan(math.radians(b_))
    x = tb / (ta + tb); y = x * ta           # apex for a base of length 1
    W, H = 280, 170; sc = min(W / max(1, x, 1 - min(0, x)), H / y)
    ox = 40 - min(0, x) * sc; oy = 20 + y * sc
    A = (ox, oy); B = (ox + sc, oy); C = (ox + x * sc, oy - y * sc)
    def lab(P, Q1, Q2, s_, r=34):
        ux = (Q1[0] - P[0]) / math.dist(P, Q1) + (Q2[0] - P[0]) / math.dist(P, Q2)
        uy = (Q1[1] - P[1]) / math.dist(P, Q1) + (Q2[1] - P[1]) / math.dist(P, Q2)
        n = math.hypot(ux, uy) or 1
        return text(P[0] + ux / n * r, P[1] + uy / n * r + 5, s_, 14, weight=700)
    bb = [poly([A, B, C], TL, INK, 2.5), lab(A, B, C, f"{a}°", 30 if a > 40 else 44), lab(B, A, C, f"{b_}°", 30 if b_ > 40 else 44), lab(C, A, B, lab_c, 30)]
    return svg(int(max(A[0], B[0], C[0])) + 40, int(oy) + 20, "".join(bb), f"Triangle with angles {a} and {b_} degrees")

def y7_m05(L):
    sk = "Y7-M-05"
    if L == 1:
        a = ri(10, 175)
        if a in (90,): return None
        kind = "acute" if a < 90 else "obtuse"
        if R.random() < .3: a = ri(181, 350); kind = "reflex"
        opts = ["acute", "right", "obtuse", "reflex", "straight"]
        w = [(o, "mixed up the names of angle types") for o in opts if o != kind]
        return Q(sk, 1, f"What type of angle measures {a}°?", kind, w[:3], f"Acute < 90°, right = 90°, obtuse between 90° and 180°, reflex between 180° and 360°. {a}° is {kind}.", "", mode="any", th="Fluency", sort=False)
    if L == 2:
        a = ri(25, 155)
        return Q(sk, 2, "Find the value of x.", f"{180 - a}°", [(f"{360 - a}°", "used 360° instead of 180°"), (f"{90 - a}°" if a < 90 else f"{a - 90}°", "used 90°"), (f"{a}°", "thought the angles are equal")],
                 f"Angles on a straight line add to 180°. x = 180° - {a}° = {180 - a}°.", "Angles on a straight line add to 180°.", mode="any", dg="Angles on a straight line", pic=angle_line_pic(a))
    if L == 3:
        a, b_ = ri(28, 78), ri(28, 78)
        if not 30 <= 180 - a - b_ <= 115: return None
        return Q(sk, 3, "Find the size of angle x in this triangle.", f"{180 - a - b_}°", [(f"{360 - a - b_}°", "used 360° instead of 180°"), (f"{a + b_}°", "added the two angles"), (f"{90 - (a + b_) // 4}°", "guessed from the picture")],
                 f"Angles in a triangle add to 180°. x = 180° - {a}° - {b_}° = {180 - a - b_}°.", "", mode="any", dg="Triangle with two angles given", pic=tri_angles_pic(a, b_))
    if L == 4:
        a, b_ = ri(70, 140), ri(60, 120); c = 360 - a - b_
        if c < 40: return None
        cx, cy = 150, 130
        r1 = 90; r2 = r1 + a; r3 = r2 + b_
        bb = [line(cx, cy, *ray(cx, cy, r, 110), INK, 3) for r in (r1, r2, r3)]
        bb += [arc(cx, cy, 30, r1, r2), arc(cx, cy, 36, r2, r3, YL), arc(cx, cy, 24, r3, r1 + 360, TEAL),
               angle_label(cx, cy, r1, r2, 58, f"{a}°"), angle_label(cx, cy, r2, r3, 58, f"{b_}°"), angle_label(cx, cy, r3, r1 + 360, 54, "x")]
        pic = svg(300, 260, "".join(bb), f"Three angles around a point, two are {a} and {b_} degrees")
        return Q(sk, 4, "Three angles meet at a point. Find x.", f"{c}°", [(f"{180 - a - b_ if a + b_ < 180 else a + b_ - 180}°", "used 180° instead of 360°"), (f"{a + b_}°", "added the two angles"), (f"{c + 10}°", "made a subtraction mistake")],
                 f"Angles around a point add to 360°. x = 360° - {a}° - {b_}° = {c}°.", "Angles around a point add to 360°.", mode="any", th="Understanding", dg="Angles at a point", pic=pic)
    a = ri(20, 100)
    if a % 2: a += 1
    base = (180 - a) // 2
    return Q(sk, 5, f"An isosceles triangle has one angle of {a}° between its two equal sides. What size is each of the other two angles?", f"{base}°",
             [(f"{a}°", "thought all the angles were equal"), (f"{180 - a}°", "did not share between the two angles"), (f"{(180 - a) // 3}°", "divided by 3")],
             f"The other two angles are equal. 180° - {a}° = {180 - a}°. {180 - a}° ÷ 2 = {base}°.", "The two base angles are equal.", steps="Multi-step", mode="any", th="Reasoning")

# ---------------- Year 7 space ----------------
PRISMS = {"triangular": 3, "square": 4, "pentagonal": 5, "hexagonal": 6, "octagonal": 8}
def shape_pic(name):
    P = {"square": [(0, 0), (1, 0), (1, 1), (0, 1)], "rectangle": [(0, 0), (1.7, 0), (1.7, 1), (0, 1)], "parallelogram": [(0, 0), (1.5, 0), (2, 1), (.5, 1)],
         "rhombus": [(1, 0), (2, .7), (1, 1.4), (0, .7)], "isosceles triangle": [(0, 1.4), (1.2, 1.4), (.6, 0)]}
    if name in P: pts = P[name]
    else:
        n = {"equilateral triangle": 3, "regular pentagon": 5, "regular hexagon": 6, "regular octagon": 8}[name]
        pts = [(1 + math.cos(math.radians(-90 + 360 * i / n + (180 / n if n % 2 == 0 else 0))), 1 + math.sin(math.radians(-90 + 360 * i / n + (180 / n if n % 2 == 0 else 0)))) for i in range(n)]
    xs = [x for x, _ in pts]; ys = [y for _, y in pts]; sc = 150 / max(max(xs) - min(xs), max(ys) - min(ys))
    P2 = [(20 + (x - min(xs)) * sc, 20 + (y - min(ys)) * sc) for x, y in pts]
    return svg(int(max(p[0] for p in P2)) + 20, int(max(p[1] for p in P2)) + 20, poly(P2, TL, INK, 2.5), f"A {name}")

MCOL = {"red": "#e0533d", "blue": "#3b7dd8", "green": "#3fa45b", "yellow": "#f6c445"}
def marbles_pic(cols, ns):
    items = [c for c, n in zip(cols, ns) for _ in range(n)]
    rr = random.Random(len(items) * 7 + ns[0]); rr.shuffle(items)
    per = 6; b = [f'<path d="M20,40 Q20,20 40,20 L250,20 Q270,20 270,40 L262,{60 + 34 * ((len(items) - 1) // per)} Q258,{80 + 34 * ((len(items) - 1) // per)} 238,{80 + 34 * ((len(items) - 1) // per)} L52,{80 + 34 * ((len(items) - 1) // per)} Q32,{80 + 34 * ((len(items) - 1) // per)} 28,{60 + 34 * ((len(items) - 1) // per)} Z" fill="{YLL}" stroke="{INK}" stroke-width="2.5"/>']
    for i, c in enumerate(items):
        x = 55 + (i % per) * 36; y = 48 + (i // per) * 34
        b.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{MCOL[c]}" stroke="{INK}" stroke-width="1.5"/>')
        b.append(text(x, y + 5, c[0].upper(), 12, weight=700, fill="#fff" if c != "yellow" else INK))
    return svg(290, 100 + 34 * ((len(items) - 1) // per), "".join(b), "Bag with " + ", ".join(f"{n} {c}" for c, n in zip(cols, ns)) + " marbles")

def y7_s01(L):
    sk = "Y7-S-01"
    nme, n = ch(list(PRISMS.items()))
    if L == 1:
        return Q(sk, 1, f"How many faces does a {nme} prism have?", n + 2, [(n, "counted only the side faces"), (n + 1, "counted only one end"), (3 * n, "gave the number of edges")],
                 f"It has 2 {nme[:-2] if nme.endswith('al') else nme} ends and {n} rectangular sides: {n + 2} faces.", "", mode="any", th="Fluency", typed=R.random() < .3,
                 dg=f"Picture of a {nme} prism", pic=solid('prism', n, f'{nme.capitalize()} prism') if n != 4 else solid('box', label='Square prism'))
    if L == 2:
        return Q(sk, 2, f"How many edges does a {nme} pyramid have?", 2 * n, [(n, "counted only the base edges"), (n + 1, "gave the number of faces"), (3 * n, "used the rule for a prism")],
                 f"The base has {n} edges and there are {n} edges up to the top: {2 * n}.", "", mode="any", typed=R.random() < .3,
                 dg=f"Picture of a {nme} pyramid", pic=solid('pyramid', n, f'{nme.capitalize()} pyramid'))
    if L == 3:
        base = {3: "triangle", 4: "square or rectangle", 5: "pentagon", 6: "hexagon", 8: "octagon"}
        e = 3 * n
        w = [(base[m], "used the wrong rule for edges") for m in base if m != n]
        return Q(sk, 3, f"A prism has {e} edges. What shape is its base?", base[n], R.sample(w, 3), f"A prism with an n-sided base has 3n edges. {e} ÷ 3 = {n}, so the base is {'an' if base[n][0] in 'aeiou' else 'a'} {base[n]}.",
                 "Count the edges of a cube to find the rule.", mode="any", th="Reasoning", sort=False)
    if L == 4:
        nets = [(f"2 {('triangles', 'squares', 'pentagons', 'hexagons', 'octagons')[[3, 4, 5, 6, 8].index(n)]} and {n} rectangles", f"{nme} prism"),
                (f"1 {('triangle', 'square', 'pentagon', 'hexagon', 'octagon')[[3, 4, 5, 6, 8].index(n)]} and {n} triangles" if n != 3 else "4 triangles", f"{nme} pyramid")]
        net, ans = ch(nets)
        others = [f"{k} prism" for k in PRISMS if k != nme] + [f"{k} pyramid" for k in PRISMS if k != nme] + [f"{nme} {'pyramid' if 'prism' in ans else 'prism'}"]
        w = [(o, "mixed up the shapes in the net") for o in [others[-1]] + R.sample(others[:-1], 2)]
        return Q(sk, 4, f"A net is made of {net}. Which object does it fold into?", ans, w, f"{net.capitalize()} fold to make a {ans}.", "", mode="any", th="Reasoning", sort=False)
    f, v = ri(5, 12), ri(6, 16); e = f + v - 2
    return Q(sk, 5, f"For any prism or pyramid, faces + vertices - edges = 2. An object has {v} vertices and {e} edges. How many faces does it have?", f,
             [(e - v, "subtracted without the 2"), (e + v - 2, "added the vertices and edges"), (f + 2, "added 2 instead of subtracting")],
             f"F + {v} - {e} = 2, so F = 2 + {e} - {v} = {f}.", "", mode="any", th="Reasoning", typed=R.random() < .4)

def y7_s02(L):
    sk = "Y7-S-02"
    if L == 1:
        pts = R.sample([(x, y) for x in range(1, 7) for y in range(1, 7) if x != y], 4)
        labs = "ABCD"; t = ri(0, 3); x, y = pts[t]
        pic = grid_plane([(px, py, labs[i]) for i, (px, py) in enumerate(pts)], 0, 7, 30, "Grid with points A, B, C and D")
        sw = [i for i, p in enumerate(pts) if p == (y, x)]
        w = [(f"Point {labs[i]}", "swapped x and y" if (pts[i] == (y, x)) else "read the grid wrongly") for i in range(4) if i != t]
        return Q(sk, 1, f"Which point is at ({x}, {y})?", f"Point {labs[t]}", w, f"Go {x} across and {y} up. That is point {labs[t]}.", "Across first, then up.", mode="any", th="Fluency", dg="Coordinate grid", pic=pic, sort=False)
    if L == 2:
        x, y = ch([-1, 1]) * ri(1, 5), ch([-1, 1]) * ri(1, 5)
        if abs(x) == abs(y): return None
        pic = grid_plane([(x, y, "P")], -6, 6, 22, "Coordinate plane with point P")
        w = [(f"({y}, {x})", "swapped x and y"), (f"({-x}, {y})", "got the sign of x wrong"), (f"({x}, {-y})", "got the sign of y wrong")]
        return Q(sk, 2, "What are the coordinates of point P?", f"({x}, {y})", w, f"P is {abs(x)} {'right' if x > 0 else 'left'} and {abs(y)} {'up' if y > 0 else 'down'}: ({x}, {y}).", "", mode="any", dg="Coordinate plane with point", pic=pic, sort=False)
    if L == 3:
        x, y = ri(-4, 4), ri(-4, 4); dx, dy = ri(2, 5), ri(2, 5); sx, sy = ch([-1, 1]), ch([-1, 1])
        nx, ny = x + sx * dx, y + sy * dy
        lr = "right" if sx > 0 else "left"; ud = "up" if sy > 0 else "down"
        w = [(f"({x - sx * dx}, {y + sy * dy})", f"moved {'left' if sx > 0 else 'right'} instead of {lr}"), (f"({x + sx * dx}, {y - sy * dy})", f"moved {'down' if sy > 0 else 'up'} instead of {ud}"), (f"({x + sy * dy}, {y + sx * dx})", "mixed up the two moves")]
        return Q(sk, 3, f"Point ({x}, {y}) is moved {dx} units {lr} and {dy} units {ud}. Where is it now?", f"({nx}, {ny})", w,
                 f"x: {x} {'+' if sx > 0 else '-'} {dx} = {nx}. y: {y} {'+' if sy > 0 else '-'} {dy} = {ny}.", "Left/right changes x. Up/down changes y.", steps="Multi-step", mode="any", sort=False)
    if L == 4:
        x1, y1 = ri(-5, 0), ri(-4, 0); w_, h_ = ri(3, 6), ri(2, 5)
        P = [(x1, y1), (x1 + w_, y1), (x1 + w_, y1 + h_), (x1, y1 + h_)]
        miss = ri(0, 3); given = [p for i, p in enumerate(P) if i != miss]
        mx, my = P[miss]
        w = [(f"({my}, {mx})", "swapped x and y"), (f"({-mx}, {my})", "got the sign wrong"), (f"({mx + 1}, {my + 1})", "did not line up with the other corners")]
        return Q(sk, 4, "Three corners of a rectangle are at " + ", ".join(f"({a}, {b})" for a, b in given) + ". Where is the fourth corner?", f"({mx}, {my})", w,
                 f"Opposite sides of a rectangle line up. The missing corner shares an x-value with one corner and a y-value with another: ({mx}, {my}).", "Draw it on a grid.", mode="any", th="Reasoning", sort=False)
    x, y = ri(1, 6) * ch([-1, 1]), ri(1, 6) * ch([-1, 1]); axis = ch(["y-axis", "x-axis"])
    ans = (-x, y) if axis == "y-axis" else (x, -y)
    other = (x, -y) if axis == "y-axis" else (-x, y)
    w = [(f"({other[0]}, {other[1]})", "reflected in the other axis"), (f"({-x}, {-y})", "changed both signs"), (f"({y}, {x})", "swapped x and y")]
    return Q(sk, 5, f"Point ({x}, {y}) is reflected in the {axis}. What are the coordinates of its image?", f"({ans[0]}, {ans[1]})", w,
             f"Reflecting in the {axis} changes the sign of the {'x' if axis == 'y-axis' else 'y'}-coordinate: ({ans[0]}, {ans[1]}).", "", mode="any", th="Reasoning", sort=False)

def y7_s03(L):
    sk = "Y7-S-03"
    if L in (1, 2):
        shapes = [("square", 4, 4), ("rectangle", 2, 2), ("equilateral triangle", 3, 3), ("regular hexagon", 6, 6), ("regular pentagon", 5, 5), ("rhombus", 2, 2), ("parallelogram", 0, 2), ("regular octagon", 8, 8), ("isosceles triangle", 1, 1)]
        s, lines, rot = ch(shapes)
        pic = shape_pic(s)
        if L == 1:
            return Q(sk, 1, f"How many lines of symmetry does a {s} have?", lines, [(lines + 1, "counted an extra line"), (lines * 2 if lines else 2, "counted both ends of each line"), (max(0, lines - 1) if lines else 1, "missed a line")],
                     f"A {s} has {lines} line{'s' if lines != 1 else ''} of symmetry.", "Imagine folding it so both halves match.", mode="any", th="Fluency", typed=R.random() < .3, dg=f"A {s}", pic=pic)
        return Q(sk, 2, f"What is the order of rotational symmetry of a {s}?", rot, [(rot + 1, "counted the start position twice"), (lines if lines != rot else rot * 2, "gave the lines of symmetry"), (max(1, rot // 2) if rot > 2 else 4, "counted only half a turn")],
                 f"A {s} looks the same {rot} time{'s' if rot != 1 else ''} in one full turn.", "", mode="any", typed=R.random() < .3, dg=f"A {s}", pic=pic)
    if L == 3:
        k = ch([3, 5, 6, 7]); tot = 90 * k % 360
        name = {0: "no turn (back to the start)", 90: "a quarter turn clockwise", 180: "a half turn", 270: "a quarter turn anticlockwise"}
        w = [(name[v], "did not add the turns correctly") for v in name if v != tot]
        return Q(sk, 3, f"A shape is turned a quarter turn clockwise {k} times. Which single turn gives the same result?", name[tot], w,
                 f"{k} × 90° = {90 * k}°. Take away full turns of 360°: {tot}°, which is {name[tot]}.", "4 quarter turns make a full turn.", mode="any", th="Reasoning", sort=False)
    if L == 4:
        x, y = ri(1, 6), ri(1, 6) * ch([-1, 1])
        w = [(f"({-x}, {y})", "reflected in the y-axis"), (f"({x}, {-y})", "reflected in the x-axis"), (f"({y}, {x})", "swapped the coordinates")]
        return Q(sk, 4, f"Point ({x}, {y}) is rotated 180° about the origin (0, 0). Where is its image?", f"({-x}, {-y})", w,
                 "A half turn about the origin changes the sign of both coordinates.", "", mode="any", th="Reasoning", sort=False)
    pool = list("AHIMOTUVWXYBCDEKNSZ")
    both = set("HIOX"); pick = R.sample(pool, 6)
    if not any(c in both for c in pick): pick[0] = ch(sorted(both))
    pick = sorted(set(pick))
    ans = [c for c in pick if c in both]
    return Q(sk, 5, "Select all the capital letters that have both line symmetry and rotational symmetry.", "|".join(ans), [[c, ""] for c in pick],
             "Letters with both: " + ", ".join(ans) + ". A, M, T, U, V, W, Y have only line symmetry, and N, S, Z have only rotational symmetry.", "", mode="any", th="Reasoning", fmt="multi")

def y7_s04(L):
    sk = "Y7-S-04"
    if L in (1, 2):
        k = ch([2, 5, 10, 20, 25]); cm = ri(3, 15) + ch([0, .5])
        return Q(sk, L, f"On a map, 1 cm represents {k} km. Two towns are {nf(cm)} cm apart on the map. What is the real distance?", f"{nf(cm * k)} km",
                 [(f"{nf(cm + k)} km", "added the scale"), (f"{nf(round(cm / k, 2))} km", "divided by the scale"), (f"{nf(cm * k * 10)} km", "added a zero")],
                 f"{nf(cm)} × {k} = {nf(cm * k)} km.", "Multiply the map distance by the scale.", mode="any", th="Understanding", typed=R.random() < .4)
    if L == 3:
        sc = ch([25000, 50000, 100000]); cm = ri(2, 12)
        km = cm * sc / 100000
        return Q(sk, 3, f"A map has a scale of 1 : {nf(sc)}. Two points are {cm} cm apart on the map. How far apart are they in real life?", f"{nf(km)} km",
                 [(f"{nf(km * 10)} km", "converted cm to km wrongly"), (f"{nf(cm * sc)} km", "did not change cm to km"), (f"{nf(km / 10)} km", "converted cm to km wrongly")],
                 f"{cm} × {nf(sc)} = {nf(cm * sc)} cm = {nf(cm * sc / 100)} m = {nf(km)} km.", "100 000 cm = 1 km.", steps="Multi-step", mode="calc", th="Problem-solving")
    if L == 4:
        start = ri(0, 7); turn = ch([90, 135, 180, 225, 45]); dir_ = ch(["clockwise", "anticlockwise"])
        end = (start + (turn // 45) * (1 if dir_ == "clockwise" else -1)) % 8
        D8 = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]
        wrong_end = (start - (turn // 45) * (1 if dir_ == "clockwise" else -1)) % 8
        w = [(D8[wrong_end], "turned the wrong way"), (D8[(end + 1) % 8], "turned 45° too far"), (D8[(end - 1) % 8], "did not turn far enough")]
        return Q(sk, 4, f"{nm()} faces {D8[start]} and turns {turn}° {dir_}. Which direction do they face now?", D8[end], w,
                 f"Each 45° is one step around the compass. {turn}° is {turn // 45} steps {dir_} from {D8[start]}: {D8[end]}.", "Draw a compass with 8 points.", mode="any", th="Reasoning", sort=False)
    k = ch([2, 4, 5, 8]); km = k * ri(3, 12) + ch([0, k / 2])
    return Q(sk, 5, f"On a map, 1 cm represents {k} km. Two towns are {nf(km)} km apart. How far apart are they on the map?", f"{nf(km / k)} cm",
             [(f"{nf(km * k)} cm", "multiplied instead of dividing"), (f"{nf(km - k)} cm", "subtracted the scale"), (f"{nf(km / k * 10)} cm", "put the decimal point in the wrong place")],
             f"{nf(km)} ÷ {k} = {nf(km / k)} cm.", "", mode="any", th="Reasoning", typed=R.random() < .4)

def y7_s05(L):
    sk = "Y7-S-05"
    if L == 1:
        d = ch([("has all three sides of different lengths", "scalene"), ("has exactly two sides the same length", "isosceles"), ("has all three sides the same length", "equilateral"), ("has one angle of 90°", "right-angled")])
        w = [(x, "mixed up the triangle names") for x in ["scalene", "isosceles", "equilateral", "right-angled"] if x != d[1]]
        return Q(sk, 1, f"What is the name of a triangle that {d[0]}?", d[1], w, f"A triangle that {d[0]} is {d[1]}.", "", mode="any", th="Fluency", sort=False)
    if L == 2:
        d = ch([("exactly one pair of parallel sides", "trapezium"), ("four equal sides and no right angles", "rhombus"), ("two pairs of equal sides next to each other (adjacent) and no parallel sides", "kite"), ("two pairs of parallel sides and no right angles, with sides not all equal", "parallelogram")])
        w = [(x, "mixed up the quadrilateral names") for x in ["trapezium", "rhombus", "kite", "parallelogram", "rectangle"] if x != d[1]][:3]
        return Q(sk, 2, f"Which quadrilateral has {d[0]}?", d[1], w, f"A {d[1]} has {d[0]}.", "", mode="any", sort=False)
    if L == 3:
        d = ch([("diagonals that are equal in length", "rectangle", ["rhombus", "kite", "parallelogram"]),
                ("diagonals that cross at right angles", "rhombus", ["rectangle", "parallelogram", "trapezium"])])
        return Q(sk, 3, f"Which of these shapes always has {d[0]}?", d[1], [(x, "did not check the diagonals") for x in d[2]],
                 f"A {d[1]} always has {d[0]}.", "Sketch each shape with its diagonals.", mode="any", th="Reasoning", sort=False)
    if L == 4:
        a = ri(30, 80); b_ = a; c = 180 - 2 * a
        if c <= 0 or c == a: return None
        kind = "acute" if max(a, c) < 90 else "right-angled" if c == 90 else "obtuse"
        ans = f"isosceles and {kind}"
        w = [(f"equilateral and {kind}", "thought equal angles mean all sides equal"), (f"scalene and {kind}", "did not see the two equal angles"), (f"isosceles and {'obtuse' if kind != 'obtuse' else 'acute'}", "named the angle type wrongly")]
        return Q(sk, 4, f"Two angles of a triangle are each {a}°. Which description is correct?", ans, w,
                 f"The third angle is 180° - {a}° - {a}° = {c}°. Two equal angles make it isosceles; the largest angle is {max(a, c)}°, so it is {kind}.", "Find the third angle first.", steps="Multi-step", mode="any", th="Reasoning", sort=False)
    stm = [("Every square is a rhombus.", True), ("Every rhombus is a square.", False), ("Every rectangle is a square.", False), ("Every parallelogram is a rectangle.", False), ("Every square is a rectangle.", True), ("Every kite is a rhombus.", False), ("Every rhombus is a parallelogram.", True)]
    t = ch([s for s in stm if s[1]]); f = R.sample([s for s in stm if not s[1]], 3)
    return Q(sk, 5, "Which statement is always true?", t[0], [(s[0], "mixed up which shapes belong inside other families") for s in f],
             f"{t[0]} The others are not always true.", "Think of a counter-example for each.", mode="any", th="Reasoning", sort=False)

# ---------------- Year 7 statistics and probability ----------------
SPORTS = ["Soccer", "Netball", "Cricket", "Swim", "AFL", "Tennis", "Basketball"]
def y7_d01(L):
    sk = "Y7-D-01"
    cats = R.sample(["Soccer", "Netball", "Cricket", "Tennis", "AFL", "Hockey"], 5); step = ch([2, 5, 10])
    if L == 4:
        step = 10; tot = 200
        vals = [10 * ri(1, 7) for _ in range(4)]; vals.append(tot - sum(vals))
        if not 10 <= vals[-1] <= 90: return None
    else:
        vals = [step * ri(1, 9) for _ in cats]
    if len(set(vals)) < 5: return None
    pic = bar_chart(cats, vals, "Favourite sport", "Number of students", step)
    i, j = R.sample(range(5), 2)
    if L == 1:
        return Q(sk, 1, f"The graph shows the favourite sports of some students. How many students chose {cats[i]}?", vals[i],
                 [(vals[i] + step, "read the line above"), (vals[i] - step, "read the line below"), (vals[i] // step, "counted grid lines instead of reading the scale")],
                 f"The {cats[i]} column reaches {vals[i]}.", "Read across to the scale.", mode="any", th="Fluency", dg="Column graph of favourite sports", pic=pic)
    if L == 2:
        return Q(sk, 2, f"How many more students chose {cats[i]} than {cats[j]}?" if vals[i] > vals[j] else f"How many fewer students chose {cats[i]} than {cats[j]}?", abs(vals[i] - vals[j]),
                 [(vals[i] + vals[j], "added the two columns"), (abs(vals[i] - vals[j]) + step, "misread a column"), (abs(vals[i] - vals[j]) // step, "counted grid lines instead of reading the scale")],
                 f"{cats[i]}: {vals[i]}. {cats[j]}: {vals[j]}. Difference: {abs(vals[i] - vals[j])}.", "", mode="any", dg="Column graph of favourite sports", pic=pic, typed=R.random() < .4)
    if L == 3:
        tot = sum(vals)
        return Q(sk, 3, "How many students were surveyed altogether?", tot, [(tot - vals[i], "left out a column"), (max(vals), "gave the biggest column"), (tot + step, "misread a column")],
                 " + ".join(map(str, vals)) + f" = {tot}.", "Add every column.", mode="any", dg="Column graph of favourite sports", pic=pic, typed=R.random() < .5)
    if L == 4:
        tot = sum(vals); pc = vals[i] * 100 / tot
        if pc != int(pc): return None
        return Q(sk, 4, f"What percentage of the students chose {cats[i]}?", f"{int(pc)}%", [(f"{vals[i]}%", "wrote the number as a percentage"), (f"{int(100 - pc)}%", "found the students who did not"), (f"{round(100 / 5)}%", "shared 100% equally"), (f"{int(pc) * 2}%", "used half the real total")],
                 f"Total = {tot}. {vals[i]} ÷ {tot} × 100 = {int(pc)}%.", "Find the total first.", steps="Multi-step", mode="calc", th="Problem-solving", dg="Column graph of favourite sports", pic=pic)
    tot = sum(vals); k = sorted(range(5), key=lambda x: vals[x])
    top2 = vals[k[-1]] + vals[k[-2]]
    f = F(top2, tot)
    return Q(sk, 5, "What fraction of the students chose one of the two most popular sports? Give the simplest form.", fr(f, False),
             [(f"{top2}/{tot - top2}", "compared with the other students instead of all the students"), (fr(F(vals[k[-1]], tot), False), "used only the most popular sport"), (fr(1 - f, False) if 1 - f != f else "1/3", "found the fraction who did not")],
             f"Two most popular: {vals[k[-1]]} + {vals[k[-2]]} = {top2}. Total {tot}. {top2}/{tot} = {fr(f, False)}.", "", steps="Multi-step", mode="any", th="Problem-solving", dg="Column graph of favourite sports", pic=pic)

def y7_d02(L):
    sk = "Y7-D-02"
    n = ch([5, 6, 7]); data = [ri(2, 30) for _ in range(n)]
    ctx = ch(["goals scored in each game", "points in each quiz", "books read each month", "hours of sport each week", "laps swum each day"])
    s = sorted(data)
    if L == 1:
        rng = s[-1] - s[0]
        return Q(sk, 1, f"Here are the {ctx}: {', '.join(map(str, data))}. What is the range?", rng, [(s[-1], "gave the largest value"), (abs(data[-1] - data[0]) if abs(data[-1] - data[0]) != rng else rng + 1, "used the first and last numbers in the list"), (s[-1] + s[0], "added the largest and smallest")],
                 f"Range = largest - smallest = {s[-1]} - {s[0]} = {rng}.", "", mode="any", th="Fluency", typed=R.random() < .4)
    if L == 2:
        m = ch(data); data = data + [m, m]; R.shuffle(data)
        c = {v: data.count(v) for v in data}; mode_ = max(c, key=c.get)
        if list(c.values()).count(c[mode_]) > 1: return None
        others = [v for v in set(data) if v != mode_]
        if len(others) < 3: return None
        return Q(sk, 2, f"Here are the {ctx}: {', '.join(map(str, data))}. What is the mode?", mode_, [(max(data), "chose the largest value"), (c[mode_], "gave how many times it appears"), (sorted(data)[len(data) // 2] if sorted(data)[len(data) // 2] != mode_ else min(data), "found the median")],
                 f"{mode_} appears {c[mode_]} times, more than any other value.", "The mode is the most common value.", mode="any", th="Fluency")
    if L == 3:
        if n % 2: data.append(ri(2, 30))
        s = sorted(data); med = (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
        return Q(sk, 3, f"Here are the {ctx}: {', '.join(map(str, data))}. What is the median?", nf(med),
                 [(nf((data[len(data) // 2 - 1] + data[len(data) // 2]) / 2), "did not put the numbers in order first"), (nf(s[len(s) // 2]), "chose one middle number"), (nf(round(sum(data) / len(data), 1)), "found the mean")],
                 f"In order: {', '.join(map(str, s))}. The middle two are {s[len(s) // 2 - 1]} and {s[len(s) // 2]}, so the median is {nf(med)}.", "Order the numbers first.", mode="any")
    if L == 4:
        data[-1] += (-sum(data)) % n; s = sorted(data)
        tot = sum(data); m = tot / n
        return Q(sk, 4, f"Here are the {ctx}: {', '.join(map(str, data))}. What is the mean?", int(m), [(tot, "found the total, not the mean"), (nf(round(tot / (n + 1), 1)), "divided by the wrong number"), (nf((s[n // 2] + (s[n // 2 - 1] if n % 2 == 0 else s[n // 2])) / 2), "found the median")],
                 f"Total = {tot}. Mean = {tot} ÷ {n} = {int(m)}.", "Add them up and share equally.", steps="Multi-step", mode="calc", typed=R.random() < .4)
    known = data[:n - 1]; target = ri(8, 25); need = target * n - sum(known)
    if not (0 < need <= 40): return None
    return Q(sk, 5, f"The mean of {n} numbers is {target}. {n - 1} of the numbers are {', '.join(map(str, known))}. What is the missing number?", need,
             [(target, "thought the missing number equals the mean"), (target * n, "found the total only"), (need + target, "made an adding mistake")],
             f"Total must be {target} × {n} = {target * n}. Known total = {sum(known)}. Missing = {target * n} - {sum(known)} = {need}.", "Mean × how many = total.", steps="Multi-step", mode="calc", th="Problem-solving", typed=True)

def y7_p01(L):
    sk = "Y7-P-01"
    cols = R.sample(["red", "blue", "green", "yellow"], 3); ns = [ri(1, 9) for _ in cols]
    tot = sum(ns)
    if L == 1:
        f = F(ns[0], tot)
        return Q(sk, 1, f"A bag has {ns[0]} {cols[0]}, {ns[1]} {cols[1]} and {ns[2]} {cols[2]} marbles. One marble is taken without looking. What is the probability it is {cols[0]}?",
                 f"{ns[0]}/{tot}", [(f"{ns[0]}/{tot - ns[0]}", "compared with the other marbles instead of all of them"), (f"1/{tot}", "found the chance of one particular marble"), (f"1/3", "thought each colour is equally likely")],
                 f"There are {tot} marbles and {ns[0]} are {cols[0]}: {ns[0]}/{tot}.", "Probability = favourable ÷ total.", mode="any", th="Fluency", sort=False,
                 dg="Bag of coloured marbles", pic=marbles_pic(cols, ns))
    if L == 2:
        p = ch([F(1, 2), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(1, 10), F(3, 10), F(1, 20)])
        return Q(sk, 2, f"The probability of an event is {fr(p, False)}. What is this as a decimal?", nf(float(p)), [(f"{p.numerator}.{p.denominator}", "wrote the digits with a point"), (nf(float(p) * 10), "put the decimal point in the wrong place"), (nf(float(1 - p)), "found the probability it does not happen")],
                 f"{p.numerator} ÷ {p.denominator} = {nf(float(p))}.", "", mode="nc", th="Fluency")
    if L == 3:
        k = ri(2, 5); fav = 6 - k
        f = F(fav, 6)
        return Q(sk, 3, f"A normal six-sided dice is rolled. What is the probability of rolling a number greater than {k}?", fr(f, False),
                 [(fr(F(k, 6), False), "counted the numbers not greater than " + str(k)), (fr(F(fav - 1, 6), False) if fav > 1 else "1/2", "did not include " + str(k + 1)), (fr(F(fav + 1, 6), False), "included " + str(k))],
                 f"Numbers greater than {k}: {', '.join(str(i) for i in range(k + 1, 7))}. That is {fav} out of 6 = {fr(f, False)}.", "", mode="any")
    if L == 4:
        p = ch([.15, .35, .4, .62, .27, .08])
        return Q(sk, 4, f"The probability that it rains tomorrow is {nf(p)}. What is the probability that it does not rain tomorrow?", nf(round(1 - p, 2)),
                 [(nf(p), "gave the chance that it rains"), (nf(round(10 - p, 2)) if False else nf(round(.9 - p, 2)) if p < .9 else "0.5", "subtracted from the wrong number"), (nf(round(1 - p + .1, 2)), "made a subtraction mistake")],
                 f"P(not rain) = 1 - {nf(p)} = {nf(round(1 - p, 2))}.", "Probabilities of all outcomes add to 1.", mode="any", th="Understanding")
    trials = ch([60, 120, 180, 240, 300]); e = trials // 6
    return Q(sk, 5, f"A fair dice is rolled {trials} times. About how many times would you expect to roll a 6?", e,
             [(6, "gave the number on the dice"), (trials // 2, "thought it is a 50-50 chance"), (trials // 10, "divided by 10")],
             f"P(6) = 1/6. 1/6 of {trials} = {e}.", "", mode="any", th="Reasoning", typed=R.random() < .4)

def y7_p02(L):
    sk = "Y7-P-02"
    if L <= 2:
        ev = [("rolling a 7 on a normal six-sided dice", "impossible"), ("the sun rising tomorrow", "certain"), ("tossing a coin and getting heads", "even chance"),
              ("rolling a number less than 6 on a dice", "likely"), ("picking a red card from 1 red and 9 black cards", "unlikely")]
        e = ch(ev)
        w = [(x, "chose the wrong place on the chance scale") for x in ["impossible", "unlikely", "even chance", "likely", "certain"] if x != e[1]][:3]
        return Q(sk, L, f"Which word best describes the chance of {e[0]}?", e[1], w, f"The chance of {e[0]} is {e[1]}.", "", mode="any", th="Understanding", sort=False)
    if L in (3, 4):
        n = ch([20, 40, 50, 25]); h = ri(n // 4, 3 * n // 4)
        f = F(h, n)
        col = ch(["red", "blue", "green"])
        return Q(sk, L, f"A spinner was spun {n} times and landed on {col} {h} times. What is the relative frequency of {col}?", fr(f, False),
                 [(f"{h}/{n - h}", "compared with the other results instead of the total"), (f"1/{n}", "used one spin"), (fr(1 - f, False) if f != F(1, 2) else "1/4", "found the frequency of not " + col)],
                 f"Relative frequency = {h} ÷ {n} = {fr(f, False)}.", "", mode="any", sort=False)
    n = ch([40, 50, 80]); h = ri(n // 5, n // 2); N = ch([200, 400, 500, 1000])
    if (h * N) % n: return None
    return Q(sk, 5, f"In {n} spins, a spinner landed on blue {h} times. Based on this, about how many times would it land on blue in {N} spins?", h * N // n,
             [(h, "used the same number"), (h * N // n // 2, "halved it"), (N - h * N // n, "found the spins not on blue")],
             f"Relative frequency = {h}/{n}. {h}/{n} × {N} = {h * N // n}.", "", steps="Multi-step", mode="calc", th="Problem-solving", typed=R.random() < .4)

Y7_SKILLS = {
    "Y7-N-01": ("Place value: decimals to thousandths and numbers in the millions", "AC9M6N04, AC9M7N01"),
    "Y7-N-02": ("Integers: negative numbers in context and on a number line", "AC9M6N01"),
    "Y7-N-03": ("Primes, factors, multiples, square and triangular numbers", "AC9M6N02"),
    "Y7-N-04": ("Equivalent fractions, comparing and ordering fractions, mixed numbers", "AC9M6N03"),
    "Y7-N-05": ("Adding and subtracting fractions with related denominators", "AC9M6N05"),
    "Y7-N-06": ("Fractions of quantities", "AC9M6N06"),
    "Y7-N-07": ("Decimal calculations without a calculator", "AC9M6N04, AC9M6N06"),
    "Y7-N-08": ("Percentages of quantities and discounts", "AC9M6N07"),
    "Y7-N-09": ("Converting fractions, decimals and percentages", "AC9M6N07"),
    "Y7-N-10": ("Whole-number calculations and multi-step problems", "AC9M6N09"),
    "Y7-N-11": ("Rounding and estimating", "AC9M6N08"),
    "Y7-N-12": ("Order of operations and brackets", "AC9M6A02"),
    "Y7-N-13": ("Money problems and best buys", "AC9M6N09"),
    "Y7-N-14": ("Ratios and rates", "AC9M7N09"),
    "Y7-A-01": ("Number patterns and rules from tables", "AC9M6A01"),
    "Y7-A-02": ("Finding unknown values in equations", "AC9M6A02"),
    "Y7-A-03": ("Algebraic expressions and substituting into formulas", "AC9M7A02"),
    "Y7-M-01": ("Converting metric units", "AC9M6M01"),
    "Y7-M-02": ("Perimeter and area of rectangles, triangles and composite shapes", "AC9M6M02, AC9M7M01"),
    "Y7-M-03": ("Volume and capacity of rectangular prisms", "AC9M7M02"),
    "Y7-M-04": ("Time: 12- and 24-hour time and durations", "AC9M6M03"),
    "Y7-M-05": ("Angles: on a line, around a point and in triangles", "AC9M6M04, AC9M7M04"),
    "Y7-S-01": ("3D objects: faces, edges, vertices and nets", "AC9M6SP01"),
    "Y7-S-02": ("Cartesian plane: coordinates in all four quadrants", "AC9M6SP02"),
    "Y7-S-03": ("Symmetry, rotations and reflections", "AC9M6SP03"),
    "Y7-S-04": ("Maps, scales and compass directions", "AC9M6SP03"),
    "Y7-S-05": ("Classifying triangles and quadrilaterals", "AC9M7SP02"),
    "Y7-D-01": ("Reading and interpreting graphs", "AC9M6ST01, AC9M6ST02"),
    "Y7-D-02": ("Mean, median, mode and range", "AC9M7ST02"),
    "Y7-P-01": ("Probability as a fraction, decimal and percentage", "AC9M6P01"),
    "Y7-P-02": ("Chance language, relative frequency and expected results", "AC9M6P02, AC9M6P03"),
}
Y7_T = [y7_n01, y7_n02, y7_n03, y7_n04, y7_n05, y7_n06, y7_n07, y7_n08, y7_n09, y7_n10, y7_n11, y7_n12, y7_n13, y7_n14,
        y7_a01, y7_a02, y7_a03, y7_m01, y7_m02, y7_m03, y7_m04, y7_m05, y7_s01, y7_s02, y7_s03, y7_s04, y7_s05,
        y7_d01, y7_d02, y7_p01, y7_p02]

# ---------------- extra Year 7 question types seen in past papers ----------------
UNITS = [("the mass of a mouse", "grams", [("kilograms", "chose a unit that is too big"), ("millilitres", "used a unit for capacity"), ("millimetres", "used a unit for length")]),
         ("the mass of a truck", "tonnes", [("grams", "chose a unit that is too small"), ("litres", "used a unit for capacity"), ("kilometres", "used a unit for length")]),
         ("the distance from Perth to Darwin", "kilometres", [("centimetres", "chose a unit that is too small"), ("kilograms", "used a unit for mass"), ("square metres", "used a unit for area")]),
         ("the amount of water in a bathtub", "litres", [("millilitres", "chose a unit that is too small"), ("kilograms", "used a unit for mass"), ("cubic kilometres", "chose a unit that is too big")]),
         ("the area of a classroom floor", "square metres", [("metres", "used a unit for length"), ("cubic metres", "used a unit for volume"), ("square kilometres", "chose a unit that is too big")]),
         ("the thickness of a coin", "millimetres", [("metres", "chose a unit that is too big"), ("grams", "used a unit for mass"), ("millilitres", "used a unit for capacity")]),
         ("the amount of medicine in a spoon", "millilitres", [("litres", "chose a unit that is too big"), ("grams", "used a unit for mass"), ("centimetres", "used a unit for length")])]
def y7x_units(L):
    what, ans, w = ch(UNITS)
    return Q("Y7-M-01", 1, f"Which unit is the most suitable for measuring {what}?", ans, w, f"{what.capitalize()} is best measured in {ans}.", "", mode="any", th="Understanding", sort=False)

def y7x_mass_total(L):
    a, b = ri(9, 16) * 50, ri(9, 16) * 50; g = ch([200, 250, 400, 500])
    kg = (a + b) * g / 1000
    return Q("Y7-M-01", 4, f"Each day a factory makes {nf(a)} cans of tomato soup and {nf(b)} cans of pumpkin soup. Each can holds {g} grams of soup. How many kilograms of soup does the factory make each day?",
             f"{nf(kg)} kg", [(f"{nf(kg * 1000)} kg", "did not change grams to kilograms"), (f"{nf(kg / 10)} kg", "divided by 10 000"), (f"{nf(a * g / 1000)} kg", "used only one kind of soup")],
             f"Cans: {nf(a)} + {nf(b)} = {nf(a + b)}. Grams: {nf(a + b)} × {g} = {nf((a + b) * g)} g. ÷ 1000 = {nf(kg)} kg.", "1000 g = 1 kg.", steps="Multi-step", mode="calc", th="Problem-solving")

def y7x_guess(L):
    for _ in range(50):
        kind = ch(["square", "multiple", "prime"])
        if kind == "square":
            a, b = R.sample([2, 3, 4, 5, 6, 9], 2)
            cands = [n * n for n in range(4, 10) if (n * n) % a == 0 and (n * n) % b == 0]
            clue = [f"My number is a square number.", f"It is divisible by {a} and by {b}.", "It has 2 digits."]
        elif kind == "multiple":
            a = ch([6, 7, 8, 9]); lo = ri(3, 6) * 10
            cands = [n for n in range(lo, lo + 10) if n % a == 0 and n % 2 == 1]
            clue = [f"My number is a multiple of {a}.", "It is odd.", f"It is between {lo} and {lo + 10}."]
        else:
            lo = ri(2, 8) * 10
            cands = [p for p in PR if lo < p < lo + 10 and (p % 10) > 5]
            clue = ["My number is prime.", f"It is between {lo} and {lo + 10}.", "Its ones digit is greater than 5."]
        if len(cands) == 1: break
    else:
        return None
    n = cands[0]
    w = [(x, "only checked some of the clues") for x in R.sample([x for x in range(max(4, n - 15), n + 16) if x != n], 3)]
    return Q("Y7-N-03", 5, "Paul gives these clues about his number. " + " ".join(clue) + " What is Paul's number?", n, w,
             f"{n} is the only number that fits every clue.", "Check each clue one at a time.", steps="Multi-step", mode="nc", th="Reasoning", typed=True)

def y7x_expr_words(L):
    a, b = ri(2, 5), ri(2, 9); x = ch(["m", "n", "p", "k"]); p1, p2 = R.sample(NAMES, 2)
    ans = f"({a} × {x}) + {b}"
    w = [(f"{a} + ({b} × {x})", "swapped the numbers"), (f"({x} ÷ {a}) + {b}", "divided instead of multiplying"), (f"{a} × ({x} + {b})", "multiplied the extra amount too")]
    return Q("Y7-A-03", 3, f"{p1} buys {a} times the number of pencils {p2} buys, plus another {b} pencils. Let {x} be the number of pencils {p2} buys. Which expression shows the number of pencils {p1} buys?",
             ans, w, f"{a} times {x} is {a} × {x}. Then add {b}: ({a} × {x}) + {b}.", "", mode="nc", th="Understanding", sort=False)

def y7x_shops(L):
    base = ri(16, 40)
    shops = [("A", base + 2, "25% off", lambda p: p * .75), ("B", base + 6, "30% off", lambda p: p * .7), ("C", base, "$4 off", lambda p: p - 4), ("D", base - 2, "10% off", lambda p: p * .9)]
    sale = [round(f(p), 2) for _, p, _, f in shops]
    if len(set(sale)) < 4: return None
    best = min(range(4), key=lambda i: sale[i])
    if sorted(sale)[1] - sale[best] < .3: return None
    pic = table_svg(["Shop", "Original price", "Discount"], [[s, money(p), d] for s, p, d, _ in shops], "Table of shirt prices and discounts at four shops")
    w = [(f"Shop {shops[i][0]}", "chose the biggest discount, not the lowest sale price" if i == 1 else "chose the lowest original price" if shops[i][1] == min(p for _, p, _, _ in shops) else "did not work out every sale price") for i in range(4) if i != best]
    return Q("Y7-N-08", 5, "The same shirt is on sale at four shops. Which shop has the lowest sale price?", f"Shop {shops[best][0]}", w,
             "Sale prices: " + "; ".join(f"{s}: {money(v)}" for (s, _, _, _), v in zip(shops, sale)) + f". The lowest is shop {shops[best][0]}.", "Work out each sale price.",
             steps="Multi-step", mode="calc", th="Problem-solving", sort=False, dg="Table of prices and discounts", pic=pic)

def y7x_fuel(L):
    use = ri(55, 95) / 10; km = ri(120, 480)
    ans = round(use * km / 100)
    exact = use * km / 100
    if abs(exact - round(exact)) > .4: return None
    return Q("Y7-N-14", 5, f"A car uses {nf(use)} litres of fuel for every 100 kilometres. How much fuel does it need for a {km} km trip? Round your answer to the nearest litre.", f"{ans} L",
             [(f"{round(use * km)} L", "forgot to divide by 100"), (f"{round(km / use)} L", "divided the distance by the fuel"), (f"{round(use * km / 1000)} L", "divided by 1000")],
             f"{km} km is {km / 100:g} lots of 100 km. {km / 100:g} × {nf(use)} = {exact:.2f} ≈ {ans} L.", "How many lots of 100 km?", steps="Multi-step", mode="calc", th="Problem-solving", typed=True)

def y7x_enlarge(L):
    k = ch([2, 3, 4])
    return Q("Y7-M-02", 5, f"{nm()} enlarges a rectangle so that its length and its width are both {['', '', 'doubled', 'tripled', 'made 4 times as long'][k]}. How many times larger is the area of the new rectangle?",
             k * k, [(k, "thought the area grows by the same amount as the sides"), (2 * k if k != 2 else 2 * k + 2, "added the two scale factors" if k != 2 else "added the side lengths"), (k ** 3, "cubed the scale factor")],
             f"Area = length × width. Both are × {k}, so the area is × {k} × {k} = {k * k}.", "Try it with a 1 by 1 square.", mode="any", th="Reasoning")

def dot_plot(vals, lo, hi, title):
    S = 36; ox, oy = 30, 20
    c = collections.Counter(vals); top = max(c.values())
    H = top * 22 + 20
    b = [line(ox, oy + H, ox + (hi - lo) * S + 20, oy + H, INK, 2.5)]
    for i, v in enumerate(range(lo, hi + 1)):
        x = ox + 10 + i * S
        b.append(line(x, oy + H, x, oy + H + 6, INK, 2)); b.append(text(x, oy + H + 24, str(v), 14))
        for k in range(c.get(v, 0)):
            b.append(f'<circle cx="{x}" cy="{oy + H - 12 - k * 22}" r="8" fill="{TEAL}" stroke="{INK}" stroke-width="1.5"/>')
    b.append(text(ox + (hi - lo) * S / 2 + 10, oy + H + 48, title, 14, weight=700))
    return svg(ox * 2 + (hi - lo) * S + 30, oy + H + 60, "".join(b), f"Dot plot of {title}")

import collections
def y7x_dotplot(L):
    lo = ri(18, 30); hi = lo + 6
    vals = [ri(lo, hi) for _ in range(ri(9, 16))]
    c = collections.Counter(vals)
    title = ch(["Mass of dogs (kg)", "Height of plants (cm)", "Number of goals"])
    pic = dot_plot(vals, lo, hi, title)
    n = len(vals)
    if L <= 2:
        return Q("Y7-D-01", 2, "Each dot on this dot plot shows one result. How many results are shown altogether?", n,
                 [(len(c), "counted the columns with dots"), (hi - lo + 1, "counted the numbers on the scale"), (max(c.values()), "counted only the tallest column")],
                 f"Count every dot: {n}.", "", mode="any", th="Fluency", dg="Dot plot", pic=pic, typed=R.random() < .4)
    m = max(c.values())
    if list(c.values()).count(m) > 1: return None
    mode_ = max(c, key=c.get)
    s = sorted(vals); rng = s[-1] - s[0]
    if L == 3:
        return Q("Y7-D-02", 3, "What is the mode of the data in this dot plot?", mode_, [(m, "gave the number of dots, not the value"), (s[-1] if s[-1] != mode_ else s[0], "chose an end value"), (s[n // 2] if s[n // 2] != mode_ else lo + 3 if lo + 3 != mode_ else lo + 1, "found the middle value")],
                 f"The tallest column of dots is at {mode_}.", "", mode="any", dg="Dot plot", pic=pic)
    return Q("Y7-D-02", 4, "What is the range of the data in this dot plot?", rng, [(hi - lo if hi - lo != rng else rng + 1, "used the ends of the scale"), (s[-1], "gave the largest value"), (m, "counted the tallest column")],
             f"Largest {s[-1]} - smallest {s[0]} = {rng}.", "Only use values that have dots.", mode="any", dg="Dot plot", pic=pic, typed=R.random() < .4)

def parallel_pic(a):
    b = [line(20, 70, 340, 70, INK, 3), line(20, 170, 340, 170, INK, 3)]
    # transversal at angle a (acute) crossing both lines
    t = math.radians(a); x1 = 130; x2 = x1 + 100 / math.tan(t)
    b.append(line(x1 - 40 / math.tan(t), 210, x2 + 40 / math.tan(t), 30, INK, 3))
    b += [text(345, 75, "›", 22, 'start', 700), text(345, 175, "›", 22, 'start', 700)]
    b.append(arc(x1 + (100 / math.tan(t)) * 0, 170, 26, 0, a)); b.append(angle_label(x1, 170, 0, a, 44, f"{a}°"))
    b.append(arc(x2, 70, 26, 180, 180 + a, YL)); b.append(angle_label(x2, 70, 180, 180 + a, 44, "x"))
    return svg(380, 230, "".join(b), f"Two parallel lines cut by a transversal, one angle {a} degrees")

def y7x_parallel(L):
    a = ri(35, 80)
    return Q("Y7-M-05", 5, "The two horizontal lines are parallel. Find the size of angle x.", f"{a}°", [(f"{180 - a}°", "thought the angles add to 180°"), (f"{90 - a}°", "used 90°"), (f"{360 - a}°", "used 360°")],
             f"The angles are alternate angles between parallel lines, so they are equal: x = {a}°.", "Look for a Z shape.", mode="any", th="Reasoning", dg="Parallel lines and a transversal", pic=parallel_pic(a))

def y7x_prob_pct(L):
    p = ch([10, 20, 25, 40, 60, 75, 15, 35]); tot = ch([20, 40, 60, 100])
    if tot * p % 100: return None
    a, b = R.sample(["red", "yellow", "blue", "green"], 2)
    return Q("Y7-P-01", 4, f"A bag holds {tot} beads that are either {a} or {b}. The probability of taking a {a} bead at random is {p}%. How many {b} beads are in the bag?", tot * (100 - p) // 100,
             [(tot * p // 100, f"found the {a} beads"), (100 - p, "gave the percentage, not the number"), (tot - p, "subtracted the percentage from the total")],
             f"P({b}) = 100% - {p}% = {100 - p}%. {100 - p}% of {tot} = {tot * (100 - p) // 100}.", "", steps="Multi-step", mode="any", th="Problem-solving", typed=R.random() < .5)

def y7x_expected(L):
    n = ch([40, 60, 80, 100, 120]); h = n // 2 + ch([-1, 1]) * ri(2, 9)
    return Q("Y7-P-02", 4, f"{nm()} flipped a fair coin {n} times and got {h} heads. What is the difference between the expected number of heads and the actual number of heads?", abs(h - n // 2),
             [(n // 2, "gave the expected number"), (n - h, "gave the number of tails"), (abs(h - n // 2) * 2, "compared heads with tails")],
             f"Expected heads = half of {n} = {n // 2}. Difference = {abs(h - n // 2)}.", "", steps="Multi-step", mode="any", th="Reasoning", typed=R.random() < .5)

def y7x_map_cell(L):
    cols = "ABCDEFGH"; c0, r0 = ri(0, 3), ri(1, 3); e, n = ri(1, 4), ri(1, 3)
    c1, r1 = c0 + e, r0 + n
    if c1 > 7 or r1 > 7: return None
    ans = f"{cols[c1]}{r1}"
    w = [(f"{cols[c0 + n]}{r0 + e}" if c0 + n <= 7 and r0 + e <= 7 else f"{cols[c1]}{r0}", "mixed up east and north"), (f"{cols[max(0, c0 - e)]}{r1}", "went west instead of east"), (f"{cols[c1]}{max(1, r0 - n)}", "went south instead of north")]
    return Q("Y7-S-04", 3, f"On a map grid, each square is 1 kilometre. {nm()}'s home is in square {cols[c0]}{r0}. The school is {e} km east and {n} km north of home. Which square is the school in? (Letters go from west to east and numbers go from south to north.)",
             ans, w, f"East {e} squares: {cols[c0]} → {cols[c1]}. North {n} squares: {r0} → {r1}. School: {ans}.", "", mode="any", sort=False)

def y7x_always(L):
    st = [("The sum of two even numbers is always even.", True), ("The product of two odd numbers is always odd.", True), ("A square number multiplied by a square number is a square number.", True),
          ("The sum of two odd numbers is always odd.", False), ("A prime number is always odd.", False), ("The sum of two square numbers is always a square number.", False),
          ("Multiplying by a number always makes it bigger.", False), ("Dividing by a number always makes it smaller.", False), ("A number divisible by 6 is always divisible by 3.", True),
          ("A number divisible by 3 is always divisible by 6.", False)]
    t = ch([s for s in st if s[1]]); f = R.sample([s for s in st if not s[1]], 3)
    return Q("Y7-N-03", 4, "Which statement is always true?", t[0], [(s[0], "did not test enough examples") for s in f], f"{t[0]} Each of the others has a counter-example.", "Try some numbers.",
             mode="any", th="Reasoning", sort=False)

def y7x_ages(L):
    g = ri(6, 19); a, b = ri(2, 3), ri(2, 9); m = a * g + b; p, q = R.sample(NAMES, 2)
    word = {2: "twice", 3: "three times"}[a]
    return Q("Y7-A-02", 3, f"{p} is {g} years old. {q}'s age is {b} years more than {word} {p}'s age. How old is {q}?", m,
             [(a * (g + b), "added before multiplying"), (g + b, "forgot to multiply"), (a * g, f"forgot the extra {b} years")],
             f"{word.capitalize()} {g} is {a * g}. Add {b}: {m}.", "", mode="any", th="Understanding", typed=R.random() < .4)

def y7x_numline(L):
    lo = ri(2, 89); n = ch([4, 5, 4, 5, 8]); k = ri(1, n - 1)
    stepv = F(1, n); val = lo + k * stepv
    W = 320; ox = 30
    b = [line(ox, 50, ox + W, 50, INK, 2.5)]
    for i in range(n + 1):
        x = ox + i * W / n; b.append(line(x, 42, x, 58, INK, 2))
    b += [text(ox, 80, str(lo), 15, weight=700), text(ox + W, 80, str(lo + 1), 15, weight=700), text(ox + k * W / n, 32, "X", 16, weight=700, fill=TEAL)]
    pic = svg(ox * 2 + W, 96, "".join(b), f"Number line from {lo} to {lo + 1} with point X")
    return Q("Y7-N-01", 3, "What number is at X on this number line?", nf(float(val)), [(nf(lo + k * .1), "counted each mark as 0.1"), (nf(lo + k / 100), "counted each mark as 0.01"), (nf(float(val + stepv)), "counted one mark too many")],
             f"There are {n} equal parts between {lo} and {lo + 1}, so each part is {nf(float(stepv))}. X is {k} parts after {lo}: {nf(float(val))}.", "Work out what one small step is worth.", mode="nc", th="Understanding",
             dg="Number line", pic=pic)

Y7_X = [(y7x_units, [1]), (y7x_mass_total, [4]), (y7x_guess, [5]), (y7x_expr_words, [3]), (y7x_shops, [5]), (y7x_fuel, [5]), (y7x_enlarge, [5]),
        (y7x_dotplot, [2, 3, 4]), (y7x_parallel, [5]), (y7x_prob_pct, [4]), (y7x_expected, [4]), (y7x_map_cell, [3]), (y7x_always, [4]), (y7x_ages, [3]), (y7x_numline, [3])]

# =====================================================================
# YEAR 9  (the Year 9 test mostly covers Year 8 content, some Year 7 and 9)
# =====================================================================
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def sup(n): return str(n).translate(SUP)
def sgn(n): return f"({n})" if n < 0 else str(n)
def lin(m, c, v="x"):
    """y = mx + c written nicely."""
    mt = "" if m == 1 else "-" if m == -1 else str(m)
    s = f"{mt}{v}" if m else ""
    if c: s = (s + (f" + {c}" if c > 0 else f" - {-c}")) if s else str(c)
    return s or "0"

def y9_n01(L):
    sk = "Y9-N-01"
    if L == 1:
        a, b, c = ri(2, 9), -ri(10, 20), -ri(2, 9)
        ans = a + b - c
        return Q(sk, 1, f"What is the value of {a} + ({b}) - ({c})?", ans, [(a + b + c, "added the last negative instead of subtracting it"), (a - b - c, "subtracted the first negative"), (-(a + b - c), "got the sign wrong")],
                 f"{a} + ({b}) = {a + b}. Subtracting {c} is the same as adding {-c}: {a + b} + {-c} = {ans}.", "Subtracting a negative is the same as adding.", mode="nc", th="Fluency")
    if L == 2:
        a, b = ri(3, 12), ri(3, 12)
        if R.random() < .5:
            return Q(sk, 2, f"What is (-{a}) × (-{b})?", a * b, [(-a * b, "thought negative × negative is negative"), (-(a + b), "added the numbers"), (a + b, "added instead of multiplying")],
                     f"A negative times a negative is positive: {a} × {b} = {a * b}.", "", mode="nc", th="Fluency")
        return Q(sk, 2, f"What is {-a * b} ÷ {b}?", -a, [(a, "forgot the sign"), (-a * b * b, "multiplied"), (-a - 1, "made a division mistake")],
                 f"Negative ÷ positive is negative: {-a * b} ÷ {b} = {-a}.", "", mode="nc", th="Fluency")
    if L == 3:
        a, b, c = ri(2, 6), ri(2, 9), ri(3, 15)
        ans = -a * b + c
        return Q(sk, 3, f"What is -{a} × {b} - (-{c})?", ans, [(-a * b - c, "subtracted instead of adding the negative"), (-a * (b + c), "added before multiplying"), (a * b + c, "lost the negative sign")],
                 f"Multiply first: -{a} × {b} = {-a * b}. Then -{a * b} - (-{c}) = -{a * b} + {c} = {ans}.", "Multiply first, then deal with the signs.", mode="nc")
    if L == 4:
        p, n = ri(12, 30) * 10, ri(2, 9) * 10
        return Q(sk, 4, f"Ben and Lee both started a game with zero points. Ben's final score was {p} points. Lee's final score was -{n} points. How many more points did Ben have than Lee?", p + n,
                 [(p - n, "subtracted without the negative"), (-(p + n), "subtracted the wrong way round"), (-(p - n), "got both the sign and the size wrong")],
                 f"{p} - (-{n}) = {p} + {n} = {p + n}.", "", mode="nc", th="Understanding", typed=R.random() < .4)
    a = ri(2, 5)
    kind = ch(["sq", "cube"])
    if kind == "sq":
        return Q(sk, 5, f"What is the value of -{a}² + (-{a})²?", 0, [(2 * a * a, f"thought -{a}² = {a * a}"), (-2 * a * a, f"thought (-{a})² = -{a * a}"), (-4 * a, "doubled instead of squaring")],
                 f"-{a}² means -({a}²) = -{a * a}. (-{a})² = {a * a}. Total 0.", "Watch where the brackets are.", mode="nc", th="Reasoning")
    return Q(sk, 5, f"What is (-{a})³?", -a ** 3, [(a ** 3, "thought the answer is positive"), (-3 * a, "multiplied by 3"), (3 * a, "multiplied by 3 and lost the sign")],
             f"(-{a}) × (-{a}) × (-{a}) = {a * a} × (-{a}) = {-a ** 3}.", "Three negatives multiplied give a negative.", mode="nc")

def y9_n02(L):
    sk = "Y9-N-02"
    if L == 1:
        b, e = ch([(2, 5), (3, 4), (5, 3), (2, 6), (4, 3), (10, 4)])
        v = b ** e
        return Q(sk, 1, f"What is the value of {b}{sup(e)}?", nf(v), [(nf(b * e), "multiplied the base by the power"), (nf(b ** (e - 1)), "multiplied one time too few"), (nf(e ** b), "swapped the base and the power")],
                 f"{b}{sup(e)} = " + " × ".join([str(b)] * e) + f" = {nf(v)}.", "", mode="nc", th="Fluency")
    if L == 2:
        n = ri(20, 140)
        r = int(n ** .5)
        if r * r == n: return None
        return Q(sk, 2, f"Between which two whole numbers is √{n}?", f"{r} and {r + 1}", [(f"{r - 1} and {r}", "rounded down too far"), (f"{n // 2 - 1} and {n // 2}", "halved instead of finding the square root"), (f"{r + 1} and {r + 2}", "went one too high")],
                 f"{r}² = {r * r} and {r + 1}² = {(r + 1) ** 2}. {n} is between them, so √{n} is between {r} and {r + 1}.", "Think of the square numbers either side.", mode="nc", th="Reasoning", sort=False)
    if L == 3:
        b = ch(["a", "x", "m", "2", "3", "5"]); p, q = ri(2, 7), ri(2, 7)
        op = ch(["×", "÷"])
        if op == "÷" and p <= q: p, q = q + 1, p
        e = p + q if op == "×" else p - q
        return Q(sk, 3, f"Simplify {b}{sup(p)} {op} {b}{sup(q)}.", f"{b}{sup(e)}", [(f"{b}{sup(p * q)}", "multiplied the powers"), (f"{b}{sup(p - q if op == '×' else p + q)}", "used the wrong rule"),
                 ((f"{int(b) * int(b)}{sup(e)}" if b.isdigit() else f"{b}{sup(e + 1)}") if op == "×" else f"1{sup(e)}", "multiplied the bases" if b.isdigit() and op == "×" else "made an index mistake")],
                 f"When {'multiplying' if op == '×' else 'dividing'} powers with the same base, {'add' if op == '×' else 'subtract'} the indices: {p} {'+' if op == '×' else '-'} {q} = {e}.", "", mode="nc", th="Fluency", sort=False)
    if L == 4:
        n = ch([12, 18, 20, 24, 28, 36, 40, 45, 50, 60, 72, 90])
        f = []; m = n
        for p_ in (2, 3, 5, 7):
            while m % p_ == 0: f.append(p_); m //= p_
        c = collections.Counter(f)
        right = " × ".join(f"{p_}{sup(k)}" if k > 1 else str(p_) for p_, k in sorted(c.items()))
        wrongs = []
        for p_, k in c.items():
            c2 = dict(c); c2[p_] = k + 1
            wrongs.append(" × ".join(f"{q}{sup(v)}" if v > 1 else str(q) for q, v in sorted(c2.items())))
        wrongs.append(f"2 × {n // 2}")
        wrongs.append(" × ".join(str(p_ * k) for p_, k in sorted(c.items())))
        w = [(x, "did not multiply back to " + str(n)) if x != f"2 × {n // 2}" else (x, "did not break it into primes") for x in wrongs if x != right]
        return Q(sk, 4, f"Which shows {n} written as a product of prime factors?", right, w, f"{n} = {' × '.join(map(str, f))} = {right}.", "Keep dividing by primes.", mode="nc", th="Understanding", sort=False)
    b, e = ch([(2, 3), (3, 2), (5, 2), (10, 3), (2, 4), (4, 2)])
    return Q(sk, 5, f"Which of these has the same value as {b}{sup(-e)}?", f"1/{b ** e}", [(f"-{b ** e}", "thought a negative power gives a negative number"), (f"-{b * e}", "multiplied and made it negative"), (f"1/{b * e}", "multiplied the base by the power")],
             f"A negative index means one over: {b}{sup(-e)} = 1/{b}{sup(e)} = 1/{b ** e}.", "", mode="nc", th="Understanding", sort=False)

def sci(m, e): return f"{nf(m)} × 10{sup(e)}"
def y9_n03(L):
    sk = "Y9-N-03"
    if L in (1, 2):
        m = ri(11, 99) / 10; e = ri(3, 7)
        if L == 1:
            v = m * 10 ** e
            return Q(sk, 1, f"What is {sci(m, e)} written as an ordinary number?", nf(round(v)), [(nf(round(v / 10)), "moved the point one place too few"), (nf(round(v * 10)), "moved the point one place too many"), (nf(m * 10 * e) if m * 10 * e != v else "1", "multiplied by 10 × " + str(e))],
                     f"Move the decimal point {e} places to the right: {nf(round(v))}.", "", mode="nc", th="Fluency")
        e = -ri(2, 5); v = m * 10 ** e
        thing = ch(["The diameter of a red blood cell", "The thickness of a sheet of paper", "The width of a hair", "The mass of a grain of sand"])
        unit = ch(["mm", "m", "g"]) if "mass" not in thing else "g"
        dec = f"{v:.{-e + 1}f}".rstrip("0")
        return Q(sk, 2, f"{thing} is {dec} {unit}. What is this in scientific notation?", f"{sci(m, e)} {unit}", [(f"{sci(m, e + 1)} {unit}", "counted the places wrongly"), (f"{sci(m, -e)} {unit}", "used a positive power"), (f"{sci(m, e - 1)} {unit}", "counted one place too many")],
                 f"Move the decimal point {-e} places right to get {nf(m)}, so the power is -{-e}: {sci(m, e)}.", "Small numbers have negative powers of 10.", mode="nc", sort=False)
    if L == 3:
        n = ri(2, 9); unit, e0 = ch([("billion", 9), ("million", 6)]); k = ch([1, 10, 100])
        val = n * k; e = e0 + len(str(k)) - 1
        return Q(sk, 3, f"Which is the same as {val} {unit}?", sci(n, e), [(sci(n, e + 3), "used too many zeros for a " + unit), (sci(n, e - 3), "used too few zeros"), (sci(n, e0), "forgot the " + str(k))],
                 f"1 {unit} = 10{sup(e0)}. {val} {unit} = {n} × 10{sup(len(str(k)) - 1)} × 10{sup(e0)} = {sci(n, e)}.", "One billion is one thousand million.", mode="nc", sort=False)
    a, b = ri(2, 4), ri(2, 4); e1, e2 = ri(3, 6), ri(2, 5)
    if L == 4:
        return Q(sk, 4, f"What is ({a} × 10{sup(e1)}) × ({b} × 10{sup(e2)})?", sci(a * b, e1 + e2) if a * b < 10 else sci(a * b / 10, e1 + e2 + 1),
                 [(sci(a * b, e1 * e2) if a * b < 10 else sci(a * b / 10, e1 * e2 + 1), "multiplied the powers"), (sci(a + b, e1 + e2), "added the numbers"), (sci(a * b, e1 + e2 - 1) if a * b < 10 else sci(a * b, e1 + e2), "did not write it in scientific notation" if a * b >= 10 else "made an index mistake")],
                 f"{a} × {b} = {a * b} and 10{sup(e1)} × 10{sup(e2)} = 10{sup(e1 + e2)}." + (f" {a * b} × 10{sup(e1 + e2)} = {sci(a * b / 10, e1 + e2 + 1)}." if a * b >= 10 else ""), "Add the powers of 10.", mode="nc", th="Fluency", sort=False)
    d = ri(15, 99) * 10 ** ri(5, 7); s = ch([3e5, 340])
    t = d / s
    if s == 340: return None
    return Q(sk, 5, f"Light travels at about 3 × 10{sup(5)} km per second. A planet is {sci(d / 10 ** (len(str(d)) - 1), len(str(d)) - 1)} km from the Sun. How many seconds does light take to reach the planet? Round to the nearest second.", nf(round(t)),
             [(nf(round(t * 10)), "made a power of ten mistake"), (nf(round(d * s / 1e12)), "multiplied instead of dividing"), (nf(round(t / 60)), "changed to minutes")],
             f"time = distance ÷ speed = {nf(d)} ÷ 300,000 ≈ {nf(round(t))} s.", "Use the calculator's ×10ˣ key, or write the numbers out.", steps="Multi-step", mode="calc", th="Problem-solving", typed=True)

def y9_n04(L):
    sk = "Y9-N-04"
    if L == 1:
        a, b = F(ri(1, 4), ri(5, 7)), F(ri(1, 4), ri(3, 5))
        if a.numerator == 0 or b.numerator == 0: return None
        p = a * b
        return Q(sk, 1, f"What is {fr(a)} × {fr(b)}?", fr(p, False), [(f"{a.numerator + b.numerator}/{a.denominator + b.denominator}", "added tops and bottoms"), (fr(a / b, False), "divided instead of multiplying"), (f"{a.numerator * b.numerator}/{a.denominator + b.denominator}", "added the bottoms")],
                 f"Multiply the tops and the bottoms: {a.numerator} × {b.numerator} / ({a.denominator} × {b.denominator}) = {fr(p, False)}.", "", mode="nc", th="Fluency", sort=False)
    if L == 2:
        a = F(ri(1, 4), ch([5, 4, 8])); d = ch([10, 20, 8, 4, 2])
        q_ = a / F(1, d)
        return Q(sk, 2, f"What is {fr(a)} ÷ 1/{d}?", fr(q_), [(fr(a / d, False), "multiplied by 1/" + str(d)), (fr(F(d) / a), "turned the wrong fraction over"), (fr(q_ + 1), "made a working mistake")],
                 f"Dividing by 1/{d} is the same as multiplying by {d}: {fr(a)} × {d} = {fr(q_)}.", "Flip the second fraction and multiply.", mode="nc", sort=False)
    if L == 3:
        cups = ri(3, 9); f = ch([F(3, 4), F(2, 3), F(1, 3), F(1, 4), F(2, 5)])
        n = int(cups / f)
        return Q(sk, 3, f"{nm()} has {cups} cups of sugar. A biscuit recipe uses {fr(f)} of a cup of sugar for each batch. What is the greatest number of batches that can be made?", n,
                 [(int(cups * f) if int(cups * f) != n else n + 2, "multiplied instead of dividing"), (n + 1, "rounded up"), (cups, "used one cup per batch")],
                 f"{cups} ÷ {fr(f)} = {cups} × {f.denominator}/{f.numerator} = {fr(F(cups) / f)}. Only whole batches count: {n}.", "How many " + fr(f) + "s fit into " + str(cups) + "?", steps="Multi-step", mode="nc", th="Problem-solving", typed=R.random() < .5)
    if L == 4:
        p, q = ri(1, 3), ri(1, 3); f1, f2 = ch([F(2, 3), F(1, 3), F(1, 2)]), ch([F(3, 4), F(1, 4), F(5, 6)])
        s = p + f1 + q + f2
        return Q(sk, 4, f"What is {fr(p + f1)} + {fr(q + f2)}?", fr(s), [(fr(s - 1), "lost the whole from the fractions"), (fr(p + q + F(f1.numerator + f2.numerator, f1.denominator + f2.denominator)), "added tops and bottoms"), (fr(s + F(1, 12)), "made a common denominator mistake")],
                 f"Wholes: {p + q}. Fractions: {fr(f1)} + {fr(f2)} = {fr(f1 + f2)}. Total {fr(s)}.", "Use a common denominator.", mode="nc", sort=False)
    a, b = ch([(F(3, 4), F(2, 3)), (F(3, 5), F(1, 2)), (F(5, 6), F(3, 4)), (F(2, 3), F(1, 2))])
    diff = ri(2, 9) * 5; z = diff / (a - b)
    if z.denominator != 1: return None
    p1, p2, p3 = R.sample(NAMES, 3)
    return Q(sk, 5, f"{p1} is {fr(a)} of the height of {p3}. {p2} is {fr(b)} of the height of {p3}. {p1} is {diff} cm taller than {p2}. How tall is {p3}?", f"{int(z)} cm",
             [(f"{int(diff / a)} cm", "divided by only one fraction"), (f"{int(diff * (a + b))} cm" if diff * (a + b) == int(diff * (a + b)) else f"{diff * 2} cm", "used the wrong fraction"), (f"{int(z * a)} cm", f"found {p1}'s height")],
             f"The difference is {fr(a)} - {fr(b)} = {fr(a - b)} of {p3}'s height. {fr(a - b)} of the height = {diff} cm, so the height = {diff} ÷ {fr(a - b)} = {int(z)} cm.", "", steps="Multi-step", mode="nc", th="Problem-solving")

def y9_n05(L):
    sk = "Y9-N-05"
    if L == 1:
        a, b = ri(5, 15), ri(5, 15); f1 = ch(["apples", "oranges", "plums"]); f2 = ch(["pears", "kiwis", "bananas"])
        pc = round(b / (a + b) * 100)
        return Q(sk, 1, f"There are {a} {f1} and {b} {f2} in a bowl. About what percentage of the fruit is {f2}?", f"{pc}%",
                 [(f"{b}%", "used the number as a percentage"), (f"{100 - pc}%", f"found the {f1}"), (f"{round(b / a * 100)}%", f"compared with the {f1} only")],
                 f"{b} ÷ {a + b} ≈ {b / (a + b):.3f} ≈ {pc}%.", "", mode="calc", th="Understanding")
    if L == 2:
        p = ri(40, 250) + ch([0, .5, .9]); g = round(p * 1.1, 2)
        return Q(sk, 2, f"A pair of sunglasses costs {money(p)} before GST. What does it cost after 10% GST is added?", money(g), [(money(p * .1), "found only the GST"), (money(p + 10), "added $10"), (money(p * .9), "took off 10%")],
                 f"10% of {money(p)} = {money(p * .1)}. {money(p)} + {money(p * .1)} = {money(g)}.", "", mode="calc", typed=R.random() < .4)
    if L == 3:
        p_ = ch([10, 12, 15, 20, 25, 30, 40]); ch_ = ch([-1, 1]) * p_; a = 100 // math.gcd(100, p_) * ri(1, 8)
        while a < 40: a *= 2
        b = a * (100 + ch_) / 100
        if b != int(b): return None
        word = "increase" if ch_ > 0 else "decrease"
        return Q(sk, 3, f"The price of a game changed from ${a} to ${int(b)}. What was the percentage {word}?", f"{abs(ch_)}%",
                 [(f"{abs(int(b) - a)}%", "gave the dollar change as a percentage"), (f"{round(abs(int(b) - a) / b * 100, 1):g}%", "divided by the new price"), (f"{round(b / a * 100)}%", "found the new price as a percentage of the old")],
                 f"Change = {abs(int(b) - a)}. {abs(int(b) - a)} ÷ {a} × 100 = {abs(ch_)}%.", "Divide the change by the original amount.", steps="Multi-step", mode="calc")
    if L == 4:
        d1, d2 = ch([(15, 10), (20, 10), (25, 20), (10, 10), (30, 10), (20, 25)])
        tot = round(100 - (100 - d1) * (100 - d2) / 100, 2)
        return Q(sk, 4, f"A shop gives {d1}% off a price. A member then gets a further {d2}% off the discounted price. What is the overall percentage discount?", f"{nf(tot)}%",
                 [(f"{d1 + d2}%", "added the two discounts"), (f"{nf(d1 * d2 / 100)}%", "multiplied the percentages"), (f"{nf(tot - 2.5)}%", "made a working mistake")],
                 f"After {d1}% off you pay {100 - d1}%. After {d2}% off that you pay {100 - d2}% of {100 - d1}% = {nf((100 - d1) * (100 - d2) / 100)}%. Discount = {nf(tot)}%.", "Try it with a $100 price.", steps="Multi-step", mode="calc", th="Reasoning")
    p1, p2 = ri(4, 12) * 5, None
    p2 = p1 + ch([10, 15, 20, 25])
    if p2 >= 100: return None
    amt = ri(2, 15) * 10
    t = amt * 100 / (p2 - p1)
    if t != int(t): return None
    return Q(sk, 5, f"By Sunday {nm()} had raised {p1}% of their fundraising target. On Monday they raised another ${amt}, which took them to {p2}% of the target. What is the target?", f"${nf(t)}",
             [(f"${nf(round(amt * 100 / p2, 2))}", f"treated ${amt} as {p2}%"), (f"${nf(round(amt * 100 / p1, 2))}", f"treated ${amt} as {p1}%"), (f"${nf(amt * (p2 - p1))}", "multiplied by the percentage difference")],
             f"${amt} is {p2}% - {p1}% = {p2 - p1}% of the target. 1% = ${nf(amt / (p2 - p1))}, so 100% = ${nf(t)}.", "What percentage does $" + str(amt) + " stand for?", steps="Multi-step", mode="calc", th="Problem-solving", typed=True)

def y9_n06(L):
    sk = "Y9-N-06"
    if L == 1:
        h = ch([.5, .25, .4, 1.5, .75]); r = ch([12, 8, 15, 20])
        return Q(sk, 1, f"For a wheelchair ramp, the ratio of the horizontal length to the height is {r}:1. The height is {nf(h)} m. What is the horizontal length?", f"{nf(h * r)} m",
                 [(f"{nf(round(h / r, 3))} m", "divided instead of multiplying"), (f"{nf(h + r)} m", "added"), (f"{nf(h * r * 10)} m", "put the decimal point in the wrong place")],
                 f"Length = {r} × height = {r} × {nf(h)} = {nf(h * r)} m.", "", mode="any", th="Understanding")
    if L == 2:
        b, g = R.sample(range(2, 9), 2)
        if b <= g: b, g = g, b
        if math.gcd(b, g) > 1: return None
        k = ri(2, 6); diff = (b - g) * k
        return Q(sk, 2, f"In a group of students the ratio of boys to girls is {b}:{g}. There are {diff} more boys than girls. How many students are in the group?", (b + g) * k,
                 [((b + g) * diff, "multiplied the parts by the difference"), (b * k, "found only the boys"), ((b + g) * k + diff, "added the difference again")],
                 f"The difference is {b - g} parts = {diff}, so 1 part = {k}. Total = {b + g} × {k} = {(b + g) * k}.", "What is one part worth?", steps="Multi-step", mode="nc", th="Problem-solving", typed=R.random() < .4)
    if L == 3:
        km1 = ch([200, 150, 250, 120]); cost = round(km1 * ri(30, 55) / 100, 2); km2 = ch([80, 60, 90, 50, 300])
        ans = round(cost / km1 * km2, 2)
        return Q(sk, 3, f"The cost of hiring a truck is directly proportional to the distance driven. It costs {money(cost)} to drive {km1} km. What does it cost to drive {km2} km?", money(ans),
                 [(money(cost - (km1 - km2)), "took away the difference in kilometres"), (money(cost * km2 / 100), "used the wrong rate"), (money(cost / km1), "found the cost of 1 km")],
                 f"Cost per km = {money(cost)} ÷ {km1} = ${cost / km1:.4g}. × {km2} = {money(ans)}.", "Find the cost of 1 km first.", steps="Multi-step", mode="calc", typed=R.random() < .4)
    if L == 4:
        s = ch([340, 15, 25, 12, 20, 30])
        thing = {340: "Sound travels at 340 metres per second", 15: "A cyclist travels at 15 metres per second", 25: "A car travels at 25 metres per second", 12: "A drone flies at 12 metres per second", 20: "A train travels at 20 metres per second", 30: "A ferry... ".strip() and "A boat travels at 30 metres per second"}[s]
        if R.random() < .5:
            return Q(sk, 4, f"{thing}. What is this speed in metres per minute?", nf(s * 60), [(nf(s * 100), "used 100 seconds in a minute"), (nf(s / 60), "divided by 60"), (nf(s * 3600), "multiplied by 3600")],
                     f"There are 60 seconds in a minute: {s} × 60 = {nf(s * 60)} m/min.", "", mode="calc", th="Understanding")
        return Q(sk, 4, f"{thing}. What is this speed in kilometres per hour?", f"{nf(s * 3.6)} km/h", [(f"{nf(s * 60)} km/h", "multiplied by 60 only"), (f"{nf(s * 3600)} km/h", "forgot to change metres to kilometres"), (f"{nf(round(s / 3.6, 2))} km/h", "divided by 3.6")],
                 f"{s} m/s × 3600 s = {nf(s * 3600)} m per hour = {nf(s * 3.6)} km/h.", "Multiply by 3600, then divide by 1000.", steps="Multi-step", mode="calc", th="Understanding")
    p1, h1, n1 = ch([4, 3, 6]), ch([5, 6, 4, 8]), ch([1200, 900, 600])
    p2, n2 = ch([5, 2, 8, 3]), ch([1500, 1800, 300, 1200])
    if p2 == p1: return None
    h2 = F(h1 * p1, n1) * n2 / p2
    if h2.denominator != 1: return None
    return Q(sk, 5, f"It takes {p1} people {h1} hours to deliver leaflets to {nf(n1)} homes. At the same rate, how many hours should it take {p2} people to deliver leaflets to {nf(n2)} homes?", int(h2),
             [(int(h1 * n2 / n1 * 1) if (h1 * n2) % n1 == 0 else int(h2) + 1, "forgot to change the number of people"), (round(h1 * p2 / p1 * n2 / n1), "thought more people take longer"), (h1, "kept the same time")],
             f"Person-hours for {nf(n1)} homes: {p1} × {h1} = {p1 * h1}. For {nf(n2)} homes: {p1 * h1} × {nf(n2)} ÷ {nf(n1)} = {nf(float(p1 * h1 * F(n2, n1)))}. Shared by {p2} people: {int(h2)} hours.", "Work out the total person-hours first.",
             steps="Multi-step", mode="nc", th="Problem-solving", typed=True)

def y9_n07(L):
    sk = "Y9-N-07"
    if L == 1:
        m, cm = ri(2, 9), ri(1, 99)
        ans = f"{m}.{cm:02d} m"
        w = [(f"{m}.{cm} m" if cm < 10 else f"{m}.0{cm} m", "put the centimetres in the wrong place"), (f"{m + 1}.{cm:02d} m", "added an extra metre"), (f"{m}{cm:02d} m", "left out the decimal point")]
        return Q(sk, 1, f"{nm()} measures a distance of {m} metres and {cm} centimetres. How is this written in metres?", ans, w, f"{cm} cm = {cm / 100:.2f} m, so the distance is {ans}.", "100 cm = 1 m.", mode="nc", th="Fluency", sort=False)
    if L == 2:
        a, b = round(ri(100, 999) / 10, 1), round(ri(1000, 9999) / 100, 2)
        v = a + b
        if R.random() < .5:
            c = round(ri(11, 39) / 10, 1); v = (a + b) / c; ex = f"({nf(a)} + {nf(b)}) ÷ {nf(c)}"
        else:
            c = round(ri(11, 39) / 10, 1); v = (a - b / 10) * c; ex = f"({nf(a)} - {nf(b / 10)}) × {nf(c)}"
        r1 = round(v, 1)
        if abs(v * 100 % 10 - 5) < .2: return None
        return Q(sk, 2, f"What is the value of {ex}, rounded to one decimal place?", f"{r1:.1f}", [(f"{round(v, 2):.2f}", "rounded to two decimal places"), (f"{r1 + .1:.1f}" if round(v + .05, 1) != r1 else f"{r1 - .1:.1f}", "rounded the wrong way"),
                 (f"{round(eval(ex.replace('×', '*').replace('÷', '/').replace('(', '').replace(')', '')), 1):.1f}", "ignored the brackets")],
                 f"{ex} = {v:.4f}... ≈ {r1:.1f}.", "Use brackets on the calculator.", mode="calc", th="Fluency")
    if L == 3:
        d = ch([8, 16, 32, 40, 64, 20, 25]); n = ri(1, d - 1); f = F(n, d)
        if f.denominator in (2, 4, 5, 10): return None
        pages = d * ri(4, 16)
        return Q(sk, 3, f"{nm()} has read {n}/{d} of a {pages}-page book. Which decimal shows how much of the book has been read?", f"{float(f):.3f}".rstrip("0"),
                 [(f"{n / 100:.3f}".rstrip("0") if n < 100 else "0.9", "wrote the top number as hundredths"), (f"{float(1 - f):.3f}".rstrip("0"), "found the part not read"), (f"{n / (d + n):.3f}"[:5], "divided by the wrong number")],
                 f"{n} ÷ {d} = {float(f):g}. The number of pages does not matter.", "", mode="nc")
    if L == 4:
        vals = R.sample(["0.1", "-0.1", "0.01", "-0.01", "0.001", "-0.001", "1.001", "-1.01"], 4)
        mn = min(vals, key=float)
        cls = {v: "chose the number closest to zero" if abs(float(v)) == min(abs(float(x)) for x in vals) else "ignored the negative sign" if float(v) > 0 else "compared the digits, not the values" for v in vals}
        return Q(sk, 4, "Which of these numbers is the smallest: " + ", ".join(vals) + "?", mn, [(v, cls[v]) for v in vals if v != mn], f"In order: {', '.join(sorted(vals, key=float))}. The smallest is {mn}.", "Negative numbers further from zero are smaller.", mode="nc", th="Reasoning", sort=False)
    f = ch([F(2, 3), F(1, 3), F(1, 6), F(5, 6), F(1, 9), F(4, 9), F(2, 11), F(1, 12)])
    s = f"{float(f):.6f}"[:6]
    return Q(sk, 5, f"Which decimal is equal to {fr(f)}?", f"{s}...", [(s[:4], "stopped the decimal instead of letting it repeat"), (f"0.{f.numerator}{f.denominator}", "wrote the digits side by side"), (f"{float(f) * 10:.3f}", "put the decimal point in the wrong place")],
             f"{f.numerator} ÷ {f.denominator} = {float(f):.6f}... The digits repeat for ever, so it is a recurring decimal.", "Divide the top by the bottom.", mode="nc", sort=False)

def y9_n08(L):
    sk = "Y9-N-08"
    if L in (1, 2):
        r = ri(1450, 2600) / 100; h = ri(8, 25); t = ri(1500, 3500) / 100
        earn = round(r * h, 2); n = int(earn // t)
        return Q(sk, L, f"{nm()} earns {money(r)} per hour and worked {h} hours this week. They spend this week's pay on concert tickets costing {money(t)} each. What is the greatest number of tickets they can buy?", n,
                 [(n + 1, "rounded up"), (round(earn / r), "divided by the hourly rate"), (h, "bought one ticket per hour worked")],
                 f"Pay: {h} × {money(r)} = {money(earn)}. {money(earn)} ÷ {money(t)} = {earn / t:.2f}, so {n} tickets.", "You can only buy whole tickets.", steps="Multi-step", mode="calc", th="Problem-solving", typed=R.random() < .5)
    if L == 3:
        P = ch([1000, 2000, 5000, 800, 1500]); r = ch([2, 3, 4, 5, 2.5, 3.5]); I = P * r / 100
        return Q(sk, 3, f"{nm()} put {money(P)} into a simple interest account for one year and took nothing out. At the end of the year there was {money(P + I)} in the account. What was the annual interest rate?", f"{nf(r)}%",
                 [(f"{nf(I)}%", "gave the interest in dollars"), (f"{nf(round((P + I) / P * 100, 2))}%", "found the final amount as a percentage"), (f"{nf(r * 10)}%", "put the decimal point in the wrong place")],
                 f"Interest = {money(I)}. {money(I)} ÷ {money(P)} × 100 = {nf(r)}%.", "", mode="calc")
    if L == 4:
        P = ri(2, 20) * 500; r = ch([3, 4, 5, 6, 2.5, 4.5]); t = ri(2, 6); I = P * r / 100 * t
        return Q(sk, 4, f"{money(P)} is invested at {nf(r)}% per year simple interest for {t} years. How much interest is earned?", money(I),
                 [(money(P * r / 100), "found one year's interest"), (money(P + I), "gave the total, not the interest"), (money(P * r * t), "forgot to divide by 100")],
                 f"I = P × r × t = {money(P)} × {nf(r / 100)} × {t} = {money(I)}.", "Simple interest is the same every year.", mode="calc", typed=R.random() < .4)
    ex = ri(20, 300) * 1.0 + ch([0, .5]); inc = round(ex * 1.1, 2)
    return Q(sk, 5, f"A bill of {money(inc)} includes 10% GST. What was the price before GST?", money(ex),
             [(money(inc * .9), "took 10% off the total"), (money(inc - 10), "took away $10"), (money(inc * .1), "found 10% of the total")],
             f"The bill is 110% of the price. {money(inc)} ÷ 1.1 = {money(ex)}.", "The total is 110% of the original.", mode="calc", th="Reasoning")

def y9_n09(L):
    sk = "Y9-N-09"
    rate = ch([.89, 1.95, 2.05, .48, 3.98]); mins = ri(40, 75)
    est = round(rate) * mins if rate > 1 else round(rate * 2) / 2 * mins
    act = round(rate * mins, 2)
    if L <= 3:
        a, b = ri(19, 89) + ch([.2, .8, -.3]), ri(3, 9) + ch([.1, .9, -.2])
        e = round(a, -1) * round(b)
        return Q(sk, L, f"Which is the best estimate of {nf(a)} × {nf(b)}?", nf(e), [(nf(e * 10), "added an extra zero"), (nf(round(a, -1) + round(b)), "added"), (nf(e / 10), "lost a zero")],
                 f"{nf(a)} ≈ {nf(round(a, -1))} and {nf(b)} ≈ {round(b)}. {nf(round(a, -1))} × {round(b)} = {nf(e)}.", "Round each number first.", mode="nc", th="Reasoning")
    ans = "less than the actual cost" if est < act else "more than the actual cost"
    w = [("equal to the actual cost", "assumed an estimate is exact"), ("less than the actual cost" if ans != "less than the actual cost" else "more than the actual cost", "did not check which way the numbers were rounded"), ("impossible to tell", "did not compare the rounding")]
    return Q(sk, L, f"A phone call costs {money(rate)} per minute and lasts {mins} minutes. {nm()} estimates the cost by rounding the price to {money(round(rate) if rate > 1 else round(rate * 2) / 2)}. The estimate is ...", ans, w,
             f"The price was rounded {'down' if est < act else 'up'}, so the estimate {money(est)} is {ans.split(' the')[0]} the real cost {money(act)}.", "", mode="nc", th="Reasoning", sort=False)

def relabel(q, sk, L):
    return dict(q, sk=sk, d=L) if q else None

def y9_a01(L):
    sk = "Y9-A-01"
    v = ch(["x", "a", "m", "y", "p"])
    if L == 1:
        a, b, c = ri(2, 9), ri(2, 9), ri(1, 6)
        r = a + b - c
        return Q(sk, 1, f"Simplify {a}{v} + {b}{v} - {c}{v}.", f"{r}{v}" if r != 1 else v, [(f"{a + b + c}{v}", "added all the terms"), (f"{a * b - c}{v}", "multiplied the first two"), (f"{r}{v}³", "added the powers too")],
                 f"Collect like terms: {a} + {b} - {c} = {r}, so {r}{v}.", "", mode="nc", th="Fluency", sort=False)
    if L == 2:
        a, b = ri(2, 9), ri(2, 9); u, w_ = R.sample(["a", "b", "x", "y", "m", "n"], 2)
        return Q(sk, 2, f"Simplify {a}{u} × {b}{w_}.", f"{a * b}{u}{w_}", [(f"{a + b}{u}{w_}", "added the numbers"), (f"{a * b}{u} + {w_}", "added the letters"), (f"{a}{b}{u}{w_}", "wrote the numbers side by side")],
                 f"Multiply the numbers ({a} × {b} = {a * b}) and the letters: {a * b}{u}{w_}.", "", mode="nc", th="Fluency", sort=False)
    if L == 3:
        a, b, c = ri(2, 6), ri(2, 5), ri(1, 9); s = ch(["+", "-"])
        cc = c if s == "+" else -c
        return Q(sk, 3, f"Expand {a}({b}{v} {s} {c}).", lin(a * b, a * cc, v), [(lin(a * b, cc, v), "only multiplied the first term"), (lin(a + b, a * cc, v), "added instead of multiplying"), (lin(a * b, -a * cc, v), "got the sign wrong")],
                 f"{a} × {b}{v} = {a * b}{v} and {a} × {sgn(cc)} = {a * cc}. So {lin(a * b, a * cc, v)}.", "Multiply every term inside the brackets.", mode="nc", sort=False)
    if L == 4:
        g = ri(2, 6); p, q = ri(1, 5), ri(1, 9)
        if math.gcd(p, q) != 1: return None
        expr = f"{g * p}{v} + {g * q}"
        return Q(sk, 4, f"Factorise {expr} completely.", f"{g}({lin(p, q, v)})", [(f"{g * p}({v} + {q})" if p > 1 else f"{g}({v} + {g * q})", "took out a factor that does not divide both terms"), (f"{g}({lin(p, q * g, v)})", "did not divide the second term"), (f"{v}({g * p} + {g * q})", "took out the letter")],
                 f"The highest common factor of {g * p} and {g * q} is {g}. {expr} = {g}({lin(p, q, v)}).", "Find the HCF of the numbers.", mode="nc", sort=False)
    a, b = R.sample(["x", "y", "a", "b"], 2)
    return Q(sk, 5, f"Which expression is equal to -({a} - {b})?", f"{b} - {a}", [(f"-{a} - {b}", "only changed the sign of the first term"), (f"{a} - {b}", "ignored the minus sign"), (f"{a} + {b}", "changed only the second sign")],
             f"-({a} - {b}) = -{a} + {b} = {b} - {a}.", "Multiply each term by -1.", mode="nc", th="Reasoning", sort=False)

def y9_a02(L):
    sk = "Y9-A-02"
    x = ri(2, 15)
    if L == 1:
        a, b = ri(2, 9), ri(1, 20)
        return Q(sk, 1, f"Solve {a}x - {b} = {a * x - b}.", f"x = {x}", [(f"x = {(a * x - 2 * b) // a}" if (a * x - 2 * b) % a == 0 and a * x - 2 * b > 0 else f"x = {x + 1}", "subtracted instead of adding"), (f"x = {a * x}", "forgot to divide"), (f"x = {a * x - b - a}", "subtracted " + str(a))],
                 f"Add {b}: {a}x = {a * x}. Divide by {a}: x = {x}.", "Undo each step.", mode="nc", th="Fluency", sort=False)
    if L == 2:
        a, b = ri(2, 6), ri(1, 9)
        return Q(sk, 2, f"Solve {a}(x + {b}) = {a * (x + b)}.", f"x = {x}", [(f"x = {x + b}", "forgot to subtract"), (f"x = {a * (x + b) - b}", "did not divide first"), (f"x = {(a * (x + b) - b) // a}" if (a * (x + b) - b) % a == 0 else f"x = {x - 1}", "expanded the brackets wrongly")],
                 f"Divide by {a}: x + {b} = {x + b}. Subtract {b}: x = {x}.", "", mode="nc", sort=False)
    if L == 3:
        x = ri(-9, 12); a, c = ri(3, 7), ri(1, 2); b = ri(-9, 9); d = (a - c) * x + b
        if c >= a or x == 0: return None
        rs = lin(c, d, "x")
        return Q(sk, 3, f"What is the value of x if {lin(a, b, 'x')} = {rs}?", x, [(-x, "got the sign wrong"), ((d + b) // (a - c) if (d + b) % (a - c) == 0 and (d + b) // (a - c) != x else x + 2, "moved a number without changing its sign"), ((d - b) // (a + c) if (d - b) % (a + c) == 0 and (d - b) // (a + c) not in (x, -x) else x - 3, "added the x terms")],
                 f"Take {c}x from both sides: {lin(a - c, b, 'x')} = {d}. Then {'' if a - c == 1 else a - c}x = {d - b}, so x = {x}.", "Get the x terms on one side.", steps="Multi-step", mode="nc", th="Fluency", typed=R.random() < .4)
    if L == 4:
        k = ch([2, 3, 4, 5]); x = k * ri(2, 12); b = ri(1, 9)
        return Q(sk, 4, f"Solve x/{k} + {b} = {x // k + b}.", f"x = {x}", [(f"x = {x // k}", "forgot to multiply"), (f"x = {(x // k + b) * k}", "multiplied before subtracting"), (f"x = {x // k + b - b * k}" if x // k + b - b * k > 0 else f"x = {x + k}", "made a working mistake")],
                 f"Subtract {b}: x/{k} = {x // k}. Multiply by {k}: x = {x}.", "", mode="nc", sort=False)
    v1, s1, v2, s2 = ri(15, 40) * 10, ch([10, 15, 20, 25]), None, None
    s2 = s1 + ch([5, 10, 15]); w = ri(3, 12); v2 = v1 - (s2 - s1) * w
    if v2 <= 0: return None
    p1, p2 = R.sample(NAMES, 2)
    return Q(sk, 5, f"{p1} has ${v1} and saves ${s1} each week. {p2} has ${v2} and saves ${s2} each week. After how many weeks will they have the same amount?", w,
             [((v1 - v2) // s1 if (v1 - v2) % s1 == 0 and (v1 - v2) // s1 != w else w + 2, "used only one weekly amount"), ((v1 + v2) // (s1 + s2) if (v1 + v2) // (s1 + s2) != w else w - 1, "added everything"), (v1 - v2, "found the difference in money")],
             f"{v1} + {s1}w = {v2} + {s2}w, so {v1 - v2} = {s2 - s1}w and w = {w}.", "Write an equation for each person.", steps="Multi-step", mode="nc", th="Problem-solving", typed=True)

def y9_a03(L):
    sk = "Y9-A-03"
    if L == 1:
        a, c = ri(2, 4), ri(3, 9); x = ri(11, 29) / 10
        y = round(a * x * x - c, 2)
        return Q(sk, 1, f"y = {a}x² - {c}. What is the value of y when x = {nf(x)}?", nf(y), [(nf(round((a * x) ** 2 - c, 2)), f"squared {a}x instead of x"), (nf(round(a * 2 * x - c, 2)), "doubled x instead of squaring"), (nf(round(a * x * x + c, 2)), "added instead of subtracting")],
                 f"x² = {nf(round(x * x, 4))}. {a} × {nf(round(x * x, 4))} = {nf(round(a * x * x, 4))}. Minus {c} = {nf(y)}.", "Square x first.", mode="calc", th="Fluency")
    if L == 2:
        f0, r = ri(4, 12), ch([2.5, 3.5, 4, 1.5]); m = ri(6, 30); p = f0 + r * m
        return Q(sk, 2, f"The price to deliver a parcel of mass m kg is: price ($) = {f0} + {nf(r)}m. What is the mass of a parcel that costs ${p:.2f} to deliver?", f"{m} kg",
                 [(f"{nf(round(p / r, 1))} kg", f"forgot to subtract the {f0}"), (f"{nf(f0 + r * p)} kg", "substituted the price for m"), (f"{nf(round((p + f0) / r, 1))} kg", "added instead of subtracting")],
                 f"{f0} + {nf(r)}m = {nf(p)}. {nf(r)}m = {nf(p - f0)}. m = {m}.", "", steps="Multi-step", mode="calc")
    if L == 3:
        a, b = ri(2, 5), ri(1, 9)
        return Q(sk, 3, f"The equation {a}y + {b} = x is rearranged to make y the subject. Which is correct?", f"y = (x - {b}) ÷ {a}", [(f"y = (x + {b}) ÷ {a}", "added instead of subtracting"), (f"y = {a}x - {b}", "multiplied instead of dividing"), (f"y = x ÷ {a} - {b}", "divided before subtracting")],
                 f"Subtract {b}: {a}y = x - {b}. Divide by {a}: y = (x - {b}) ÷ {a}.", "Undo the operations on y.", mode="nc", th="Understanding", sort=False)
    if L == 4:
        u, a, t = ri(2, 20), ch([-3, -2, 2, 3, 4, 1.5, 9.8]), ri(2, 8)
        v = u + a * t
        return Q(sk, 4, f"The formula v = u + at gives the speed of an object. Find v when u = {u}, a = {nf(a)} and t = {t}.", nf(v), [(nf((u + a) * t), "added before multiplying"), (nf(u + a + t), "added all three"), (nf(u - a * t), "got the sign wrong")],
                 f"v = {u} + {"(" + nf(a) + ")" if a < 0 else nf(a)} × {t} = {u} + {nf(a * t)} = {nf(v)}.", "Multiply before adding.", mode="calc", th="Fluency", typed=R.random() < .4)
    a, b, h = ri(4, 12), ri(6, 18), ri(3, 10)
    if a == b: return None
    A = (a + b) * h / 2
    return Q(sk, 5, f"The area of a trapezium is A = ½(a + b)h. A trapezium has area {nf(A)} cm² and parallel sides a = {a} cm and b = {b} cm. What is its height h?", f"{h} cm",
             [(f"{nf(A / (a + b))} cm", "forgot the ½"), (f"{nf(round(2 * A / a, 1))} cm", "used only one parallel side"), (f"{nf(A * 2 - a - b)} cm", "subtracted instead of dividing")],
             f"{nf(A)} = ½ × {a + b} × h = {nf((a + b) / 2)}h. h = {nf(A)} ÷ {nf((a + b) / 2)} = {h} cm.", "", steps="Multi-step", mode="calc", th="Problem-solving", typed=R.random() < .4)

def y9_a04(L):
    sk = "Y9-A-04"
    if L in (1, 2):
        m, c = ri(-4, 5), ri(-6, 6)
        if m == 0: return None
        xs = R.sample(range(-3, 6), 4); pts = [(x, m * x + c) for x in xs]
        good = pts[0]; bad = [(x, y + ch([-2, -1, 1, 2])) for x, y in pts[1:]]
        return Q(sk, L, f"Which point lies on the line y = {lin(m, c)}?", f"({good[0]}, {good[1]})", [(f"({x}, {y})", "did not check by substituting") for x, y in bad],
                 f"Substitute x = {good[0]}: y = {m} × {sgn(good[0])} {'+' if c >= 0 else '-'} {abs(c)} = {good[1]}.", "Put the x-value into the rule.", mode="any", th="Understanding", sort=False)
    if L == 3:
        x1, y1 = ri(-4, 3), ri(-4, 4); m = ch([-3, -2, 2, 3, F(1, 2), F(-1, 2), 4]); dx = ch([2, 4]) if isinstance(m, F) else ri(1, 4)
        x2 = x1 + dx; y2 = y1 + m * dx
        if isinstance(y2, F): y2 = int(y2)
        return Q(sk, 3, f"What is the gradient of the line through ({x1}, {y1}) and ({x2}, {y2})?", fr(F(m)), [(fr(F(1) / F(m)), "divided run by rise"), (fr(-F(m)), "got the sign wrong"), (fr(F(y2 - y1)), "forgot to divide by the run")],
                 f"Gradient = rise ÷ run = ({y2} - {sgn(y1)}) ÷ ({x2} - {sgn(x1)}) = {y2 - y1} ÷ {dx} = {fr(F(m))}.", "Rise over run.", mode="nc", sort=False)
    if L == 4:
        m, c = ch([20, 30, 40, 25, 15]), ri(10, 30) * 10; xs = sorted(R.sample(range(1, 12), 4))
        pic = table_svg(["Months (x)", *map(str, xs)], [["Savings $ (y)", *[str(m * x + c) for x in xs]]], "Table of savings over months")
        return Q(sk, 4, "Holly's savings grow at a steady rate, as shown in the table. Which rule gives the amount y after x months?", f"y = {m}x + {c}",
                 [(f"y = {m * (xs[1] - xs[0])}x + {c}", "used the change between columns without dividing by the gap in months"), (f"y = {c}x + {m}", "swapped the numbers"), (f"y = {m}x + {m * xs[0] + c}", "used the first amount as the starting value")],
                 f"From x = {xs[0]} to x = {xs[1]}, y goes up {m * (xs[1] - xs[0])} in {xs[1] - xs[0]} months: {m} a month. At x = 0, y = {m * xs[0] + c} - {m * xs[0]} = {c}.", "Find the change per month.", steps="Multi-step", mode="any", th="Reasoning", sort=False, dg="Table of values", pic=pic)
    c1, m1 = ri(-3, 6), ch([-1, -2, 1, 2]); c2, m2 = ri(-4, 4), ch([1, 2, 3, -1])
    if m1 == m2: return None
    x = F(c2 - c1, m1 - m2)
    if x.denominator != 1: return None
    x = int(x); y = m1 * x + c1
    return Q(sk, 5, f"Two lines have equations y = {lin(m1, c1)} and y = {lin(m2, c2)}. Where do they cross?", f"({x}, {y})", [(f"({y}, {x})", "swapped x and y"), (f"({-x}, {y})", "got the sign of x wrong"), (f"({x}, {m2 * x - c2})", "made a substitution mistake")] if (y, x) != (x, y) else [(f"({x}, {-y})", "got the sign of y wrong"), (f"({-x}, {y})", "got the sign of x wrong"), (f"({x + 1}, {y})", "made a working mistake")],
             f"Set them equal: {lin(m1, c1)} = {lin(m2, c2)}, so x = {x}. Then y = {y}.", "At the crossing point both rules give the same y.", steps="Multi-step", mode="nc", th="Reasoning", sort=False)

def y9_a05(L):
    sk = "Y9-A-05"
    a, d = ri(2, 12), ri(3, 9)
    if L == 1:
        n = ri(15, 40)
        return Q(sk, 1, f"The nth term of a pattern is {d}n + {a}. What is the {n}th term?", d * n + a, [(d * n, f"left out the + {a}"), (d * (n + a), "added before multiplying"), (d + n + a, "added everything")],
                 f"{d} × {n} + {a} = {d * n + a}.", "", mode="nc", th="Fluency", typed=R.random() < .5)
    if L == 2:
        seq = [a + d * i for i in range(1, 5)]
        return Q(sk, 2, f"Which rule gives the nth term of {', '.join(map(str, seq))}, ...?", f"{d}n + {a}", [(f"n + {d}", "used the difference as the number added"), (f"{a + d}n + {d}", "used the first term as the multiplier"), (f"{d}n + {a + d}", "did not check the first term")],
                 f"The terms go up by {d}, so the rule is {d}n + c. When n = 1, {d} + c = {a + d}, so c = {a}.", "", mode="nc", th="Reasoning", sort=False)
    if L == 3:
        ns = [1, 3, 6, 10, 15]; sticks = [4, 10, 18, 28, 40]
        k = ch([4, 5, 6, 7]); N = k * (k + 1) // 2; S = 2 * N + 2 * k
        tbl = table_svg(["Squares", *map(str, ns[:4])], [["Sticks", *map(str, sticks[:4])]], "Table of squares and sticks")
        if k < 5: return None
        return Q(sk, 3, f"{nm()} makes staircase shapes from squares using sticks. The table shows the first few shapes. How many sticks are needed for a shape with {N} squares (the next shapes have 15, 21, 28 and 36 squares)?", S,
                 [(4 * N, "counted 4 sticks for every square"), (S - 2, "missed the last step's extra sticks"), (S + 2 * k, "added too many")],
                 f"A staircase with {k} steps has {N} squares. Sticks = 2 × squares + 2 × steps = 2 × {N} + 2 × {k} = {S}.", "Look at how the sticks grow as each step is added.", steps="Multi-step", mode="any", th="Problem-solving", dg="Table of values", pic=tbl, typed=True)
    if L == 4:
        r, s = ch([2, 3]), ri(1, 3); x0 = ri(1, 4); seq = [x0]
        for _ in range(5): seq.append(seq[-1] * r - s)
        if any(v < -100 or v > 500 for v in seq): return None
        return Q(sk, 4, f"A number pattern uses the rule: next number = previous number × {r} - {s}. The pattern starts {', '.join(map(str, seq[:4]))}, ... What is the next number?", seq[4],
                 [(seq[3] + (seq[3] - seq[2]), "added the last difference"), (seq[3] * r, f"forgot to subtract {s}"), ((seq[3] - s) * r, "subtracted before multiplying")],
                 f"{seq[3]} × {r} - {s} = {seq[4]}.", "", mode="nc", sort=False)
    n = ri(20, 60); v = a + d * (n - 1)
    return Q(sk, 5, f"The pattern {a}, {a + d}, {a + 2 * d}, ... continues. Which term is equal to {v}?", f"term {n}", [(f"term {n - 1}", "forgot the first term"), (f"term {n + 1}", "counted one too many"), (f"term {(v + a) // d}", "added the first term instead of taking it away")],
             f"nth term = {d}n + {a - d}. {d}n + {a - d} = {v}, so n = {n}.", "Find the rule first.", steps="Multi-step", mode="nc", th="Problem-solving", sort=False)

# ---------------- Year 9 measurement ----------------
def para_pic(b_, h, off, label):
    sc = min(220 / (b_ + off), 140 / h); ox, oy = 30, 20
    A = (ox, oy + h * sc); B = (ox + b_ * sc, oy + h * sc); C = (ox + (b_ + off) * sc, oy); D = (ox + off * sc, oy)
    return svg(int(C[0]) + 40, int(A[1]) + 40, poly([A, B, C, D], TL, INK, 2.5) + line(D[0], D[1], D[0], A[1], INK, 1.5, "6 4") + right_mark(D[0], A[1], 1, -1, 10) +
               text((A[0] + B[0]) / 2, A[1] + 24, f"{nf(b_)} cm", 15, weight=700) + text(D[0] + 6, (D[1] + A[1]) / 2 + 5, f"{nf(h)} cm", 15, 'start', 700), label)

def trap_pic(a, b_, h):
    sc = min(240 / b_, 140 / h); ox, oy = 30, 24; off = (b_ - a) / 2
    A = (ox, oy + h * sc); B = (ox + b_ * sc, oy + h * sc); C = (ox + (off + a) * sc, oy); D = (ox + off * sc, oy)
    return svg(int(B[0]) + 50, int(A[1]) + 40, poly([A, B, C, D], TL, INK, 2.5) + line(D[0], D[1], D[0], A[1], INK, 1.5, "6 4") +
               text((A[0] + B[0]) / 2, A[1] + 24, f"{nf(b_)} cm", 15, weight=700) + text((C[0] + D[0]) / 2, D[1] - 8, f"{nf(a)} cm", 15, weight=700) + text(D[0] + 6, (D[1] + A[1]) / 2 + 5, f"{nf(h)} cm", 15, 'start', 700),
               f"Trapezium with parallel sides {nf(a)} cm and {nf(b_)} cm, height {nf(h)} cm")

def y9_m01(L):
    sk = "Y9-M-01"
    if L == 1:
        b_, h = ri(5, 15), ri(3, 10); off = ri(2, 5)
        return Q(sk, 1, "What is the area of this parallelogram?", f"{b_ * h} cm²", [(f"{b_ * h // 2} cm²" if b_ * h % 2 == 0 else f"{b_ * h / 2} cm²", "halved, as for a triangle"), (f"{2 * (b_ + h)} cm²", "found a perimeter"), (f"{b_ + h} cm²", "added")],
                 f"Area = base × perpendicular height = {b_} × {h} = {b_ * h} cm².", "Use the perpendicular height.", mode="any", th="Fluency", dg="Parallelogram", pic=para_pic(b_, h, off, f"Parallelogram, base {b_} cm, height {h} cm"))
    if L == 2:
        a, b_, h = ri(3, 10), ri(11, 20), ri(4, 12)
        A = (a + b_) * h / 2
        return Q(sk, 2, "What is the area of this trapezium?", f"{nf(A)} cm²", [(f"{nf((a + b_) * h)} cm²", "forgot to halve"), (f"{nf(a * b_ * h / 2)} cm²", "multiplied the parallel sides"), (f"{nf(b_ * h)} cm²", "used only the longer side")],
                 f"A = ½ × ({a} + {b_}) × {h} = {nf(A)} cm².", "Average the parallel sides, then × height.", mode="any", dg="Trapezium", pic=trap_pic(a, b_, h))
    if L == 3:
        m2 = ch([2, 3, 1.5, 4, 0.5, 2.5])
        return Q(sk, 3, f"A tablecloth has an area of {nf(m2)} square metres. What is its area in square centimetres?", f"{nf(m2 * 10000)} cm²", [(f"{nf(m2 * 100)} cm²", "multiplied by 100, not 100 × 100"), (f"{nf(m2 * 1000)} cm²", "multiplied by 1000"), (f"{nf(m2 * 1000000)} cm²", "multiplied by too much")],
                 f"1 m² = 100 cm × 100 cm = 10,000 cm². {nf(m2)} × 10,000 = {nf(m2 * 10000)} cm².", "A square metre is 100 cm by 100 cm.", mode="nc", th="Understanding")
    if L == 4:
        A, B = ri(6, 14), ri(5, 12); a, b = ri(2, A - 3), ri(2, B - 2)
        per = 2 * (A + B)
        return Q(sk, 4, "What is the perimeter of this shape? All corners are right angles.", f"{per} m", [(f"{A * B - a * b} m", "found the area"), (f"{per - a - b} m", "left out the inside edges"), (f"{per + 2 * a} m", "counted an edge twice")],
                 f"Pushing the inside corner out does not change the perimeter: it is the same as a {A} by {B} rectangle, 2 × ({A} + {B}) = {per} m.", "", steps="Multi-step", mode="any", th="Reasoning", dg="L-shape", pic=lshape_pic(A, B, a, b), typed=R.random() < .4)
    A0 = ri(12, 80); k = ch([2, 3])
    return Q(sk, 5, f"A rectangle has an area of {A0} mm². Both side lengths are {['', '', 'doubled', 'tripled'][k]} to make a new rectangle. What is the area of the new rectangle?", f"{A0 * k * k} mm²",
             [(f"{A0 * k} mm²", "multiplied the area by " + str(k)), (f"{A0 * 2 * k} mm²", "doubled twice"), (f"{A0 + k * k} mm²", "added")],
             f"Each side × {k} makes the area × {k * k}: {A0} × {k * k} = {A0 * k * k} mm².", "", mode="nc", th="Reasoning")

def circle_pic(r, show="radius", unit="cm"):
    R_ = 90; cx = cy = 110
    b = [f'<circle cx="{cx}" cy="{cy}" r="{R_}" fill="{TL}" stroke="{INK}" stroke-width="2.5"/>', f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{INK}"/>']
    if show == "radius":
        b += [line(cx, cy, cx + R_, cy, INK, 2), text(cx + R_ / 2, cy - 8, f"{nf(r)} {unit}", 15, weight=700)]
    else:
        b += [line(cx - R_, cy, cx + R_, cy, INK, 2), text(cx, cy - 8, f"{nf(r * 2)} {unit}", 15, weight=700)]
    return svg(230, 230, "".join(b), f"Circle with {show} {nf(r if show == 'radius' else 2 * r)} {unit}")

def y9_m02(L):
    sk = "Y9-M-02"
    r = ri(3, 15) + ch([0, .5])
    if L == 1:
        C = round(2 * math.pi * r, 1)
        return Q(sk, 1, "What is the circumference of this circle, to one decimal place?", f"{C:.1f} cm", [(f"{math.pi * r:.1f} cm", "used the radius as the diameter"), (f"{math.pi * r * r:.1f} cm", "found the area"), (f"{2 * 3 * r:.1f} cm", "used 3 for π")],
                 f"C = 2πr = 2 × π × {nf(r)} ≈ {C:.1f} cm.", "C = 2πr or πd.", mode="calc", th="Fluency", dg="Circle with radius", pic=circle_pic(r))
    if L == 2:
        A = round(math.pi * r * r, 1)
        return Q(sk, 2, "What is the area of this circle, to one decimal place?", f"{A:.1f} cm²", [(f"{2 * math.pi * r:.1f} cm²", "found the circumference"), (f"{math.pi * (2 * r) ** 2:.1f} cm²", "used the diameter instead of the radius"), (f"{(math.pi * r) ** 2:.1f} cm²", "squared π as well")],
                 f"A = πr² = π × {nf(r)}² ≈ {A:.1f} cm².", "A = πr².", mode="calc", th="Fluency", dg="Circle with diameter", pic=circle_pic(r, "diameter"))
    if L == 3:
        d = ri(50, 75) * 10; n = ch([10, 20, 50, 100]); dist = math.pi * d * n / 1000
        opts = sorted({round(dist), round(dist / 2), round(dist * 2), round(d * n / 1000)})
        return Q(sk, 3, f"A bicycle wheel has a diameter of {d} mm. The wheel turns {n} times. About how far has the bicycle travelled?", f"{round(dist)} m",
                 [(f"{round(dist / 2)} m", "used the diameter as the radius"), (f"{round(dist * 2)} m", "used 2πd"), (f"{round(d * n / 1000)} m", "used the diameter instead of the circumference")],
                 f"One turn = πd = π × {d} mm ≈ {nf(round(math.pi * d))} mm. × {n} ≈ {nf(round(dist * 1000))} mm ≈ {round(dist)} m.", "One turn moves the bike one circumference.", steps="Multi-step", mode="calc", th="Problem-solving")
    if L == 4:
        r = ri(2, 6) * 2.5 if R.random() < .5 else ri(2, 6) * 2
        n = ch([2, 3]); R_ = r * n
        A = round(math.pi * R_ ** 2)
        return Q(sk, 4, f"A round target has a centre circle of radius {nf(r)} cm with {pl(n - 1, 'ring')} around it. Each ring is {nf(r)} cm wide. What is the area of the whole target, to the nearest square centimetre?", f"{nf(A)} cm²",
                 [(f"{nf(round(math.pi * r * r))} cm²", "used only the centre circle"), (f"{nf(round(2 * math.pi * R_))} cm²", "found the circumference"), (f"{nf(round(math.pi * (r * (n - 1)) ** 2))} cm²", "forgot to count the centre circle in the radius")],
                 f"The radius of the whole target is {n} × {nf(r)} = {nf(R_)} cm. A = π × {nf(R_)}² ≈ {nf(A)} cm².", "", mode="calc", typed=R.random() < .5)
    r = ri(4, 12); f = ch([F(1, 4), F(1, 3), F(1, 6)])
    arc_ = 2 * math.pi * r * (1 - f); P = round(arc_ + 2 * r)
    return Q(sk, 5, f"A shape is made by cutting a sector from a circle of radius {r} cm. The sector removed is {fr(f)} of the circle. What is the perimeter of the shape that is left, to the nearest centimetre?", f"{P} cm",
             [(f"{round(arc_)} cm", "left out the two straight edges"), (f"{round(2 * math.pi * r * f + 2 * r)} cm", "used the sector that was removed"), (f"{round(2 * math.pi * r + 2 * r)} cm", "used the whole circle")],
             f"Curved part = {fr(1 - f)} × 2π × {r} ≈ {arc_:.2f} cm. Add two radii: {arc_:.2f} + {2 * r} ≈ {P} cm.", "Perimeter = curved part + two straight edges.", steps="Multi-step", mode="calc", th="Problem-solving", typed=True)

def tri_prism_pic(b_, h, l):
    sc = min(150 / b_, 130 / h, 14); dl = min(l * sc, 130); ox, oy = 70, 20 + dl * .35 + h * sc
    A = (ox, oy); B = (ox + b_ * sc, oy); C = (ox, oy - h * sc); dx, dy = dl * .6, -dl * .35
    A2, B2, C2 = [(x + dx, y + dy) for x, y in (A, B, C)]
    body = poly([B, B2, C2, C], "#b9dcd8", INK, 2) + poly([A, B, C], TL, INK, 2.5) + line(*A, *A2, INK, 1.5, "6 4") + line(*A2, *B2, INK, 1.5, "6 4") + line(*A2, *C2, INK, 1.5, "6 4")
    body += text((A[0] + B[0]) / 2, A[1] + 22, f"{b_} cm", 15, weight=700) + text(A[0] - 6, (A[1] + C[1]) / 2, f"{h} cm", 15, 'end', 700) + text((B[0] + B2[0]) / 2 + 14, (B[1] + B2[1]) / 2 + 14, f"{l} cm", 15, 'start', 700)
    return svg(int(max(B2[0], C2[0])) + 70, int(oy) + 34, body, f"Triangular prism, triangle {b_} by {h} cm, length {l} cm")

def y9_m03(L):
    sk = "Y9-M-03"
    if L == 1:
        return relabel(y7_m03(2), sk, 1)
    if L == 2:
        b_, h, l = ri(3, 10), ri(3, 9), ri(5, 15)
        if b_ * h % 2: b_ += 1
        V = b_ * h // 2 * l
        return Q(sk, 2, "What is the volume of this triangular prism?", f"{V} cm³", [(f"{b_ * h * l} cm³", "forgot to halve the triangle"), (f"{b_ * h // 2} cm³", "found only the triangle's area"), (f"{b_ + h + l} cm³", "added the lengths")],
                 f"Triangle area = ½ × {b_} × {h} = {b_ * h // 2} cm². Volume = {b_ * h // 2} × {l} = {V} cm³.", "Volume = area of cross-section × length.", steps="Multi-step", mode="any", dg="Triangular prism", pic=tri_prism_pic(b_, h, l))
    if L == 3:
        r, h = ri(2, 10), ri(5, 20); V = math.pi * r * r * h
        return Q(sk, 3, f"A cylinder has a radius of {r} cm and a height of {h} cm. What is its volume, to the nearest cubic centimetre?", f"{nf(round(V))} cm³",
                 [(f"{nf(round(2 * math.pi * r * h))} cm³", "used the circumference instead of the area"), (f"{nf(round(math.pi * (2 * r) ** 2 * h))} cm³", "used the diameter"), (f"{nf(round(math.pi * r * h))} cm³", "forgot to square the radius")],
                 f"V = πr²h = π × {r}² × {h} ≈ {nf(round(V))} cm³.", "", mode="calc", typed=R.random() < .4)
    if L == 4:
        s = ch([2, 3, 4, 5]); dep = ch([30, 40, 50, 60, 25])
        lit = s * s * dep / 100 * 1000
        return Q(sk, 4, f"A square paddling pool is {s} m long and {s} m wide. One cubic metre holds 1000 litres. How many litres of water fill the pool to a depth of {dep} cm?", f"{nf(lit)} L",
                 [(f"{nf(s * s * dep * 1000)} L", "did not change cm to m"), (f"{nf(s * s * 1000)} L", "filled it to 1 m deep"), (f"{nf(lit / 10)} L", "changed cm to m wrongly")],
                 f"Volume = {s} × {s} × {dep / 100:g} = {nf(s * s * dep / 100)} m³ = {nf(lit)} L.", "Change the depth to metres.", steps="Multi-step", mode="calc", th="Problem-solving", typed=R.random() < .5)
    e = ri(4, 15)
    return Q(sk, 5, f"The total length of all the edges of a cube is {12 * e} cm. What is the volume of the cube?", f"{nf(e ** 3)} cm³",
             [(f"{nf((12 * e) ** 3)} cm³", "cubed the total edge length"), (f"{nf(e * e)} cm³", "squared instead of cubing"), (f"{nf((12 * e // 4) ** 3) if (12 * e) % 4 == 0 else e ** 3 + 1} cm³", "thought a cube has 4 edges")],
             f"A cube has 12 equal edges: {12 * e} ÷ 12 = {e} cm. Volume = {e}³ = {nf(e ** 3)} cm³.", "How many edges does a cube have?", steps="Multi-step", mode="calc", th="Problem-solving", typed=R.random() < .5)

TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (20, 21, 29)]
def right_tri_pic(a, b, la, lb, lc):
    sc = min(220 / a, 150 / b); ox, oy = 75, 20 + b * sc
    A = (ox, oy); B = (ox + a * sc, oy); C = (ox, oy - b * sc)
    return svg(int(B[0]) + 60, int(oy) + 36, poly([A, B, C], TL, INK, 2.5) + right_mark(ox, oy, 1, -1, 12) +
               text((A[0] + B[0]) / 2, oy + 24, la, 15, weight=700) + text(ox - 8, (A[1] + C[1]) / 2 + 5, lb, 15, 'end', 700) + text((B[0] + C[0]) / 2 + 14, (B[1] + C[1]) / 2 - 6, lc, 15, 'start', 700),
               f"Right-angled triangle with sides {la}, {lb} and {lc}")

def y9_m04(L):
    sk = "Y9-M-04"
    if L in (1, 2):
        a, b, c = ch(TRIPLES); k = ch([1, 2]) if c < 20 else 1; a, b, c = a * k, b * k, c * k
        return Q(sk, L, "Find the length of the longest side (the hypotenuse) of this right-angled triangle.", f"{c} cm",
                 [(f"{a + b} cm", "added the two short sides"), (f"{a * a + b * b} cm", "forgot to take the square root"), (f"{round(math.sqrt(b * b - a * a), 1) if b > a else b + 1} cm", "subtracted the squares")],
                 f"c² = {a}² + {b}² = {a * a} + {b * b} = {c * c}. c = √{c * c} = {c} cm.", "c² = a² + b²", steps="Multi-step", mode="nc" if L == 1 else "any", th="Fluency",
                 dg="Right-angled triangle", pic=right_tri_pic(a, b, f"{a} cm", f"{b} cm", "?"))
    if L == 3:
        a, b = ri(3, 15), ri(3, 15); c = math.hypot(a, b)
        if c == int(c): return None
        return Q(sk, 3, "Find the length of the hypotenuse, to one decimal place.", f"{c:.1f} cm", [(f"{a + b:.1f} cm", "added the two sides"), (f"{a * a + b * b:.1f} cm", "forgot to take the square root"), (f"{math.sqrt(abs(a * a - b * b)):.1f} cm", "subtracted the squares")],
                 f"c² = {a}² + {b}² = {a * a + b * b}. c = √{a * a + b * b} ≈ {c:.1f} cm.", "", steps="Multi-step", mode="calc", dg="Right-angled triangle", pic=right_tri_pic(a, b, f"{a} cm", f"{b} cm", "?"))
    if L == 4:
        c, a = ri(8, 20), ri(3, 7); b = math.sqrt(c * c - a * a)
        if b == int(b): return None
        return Q(sk, 4, f"A {c} m ladder leans against a wall. Its foot is {a} m from the wall. How high up the wall does the ladder reach, to one decimal place?", f"{b:.1f} m",
                 [(f"{math.hypot(a, c):.1f} m", "added the squares instead of subtracting"), (f"{c - a:.1f} m", "subtracted the lengths"), (f"{c * c - a * a:.1f} m", "forgot the square root")],
                 f"height² = {c}² - {a}² = {c * c - a * a}. height = √{c * c - a * a} ≈ {b:.1f} m.", "The ladder is the hypotenuse.", steps="Multi-step", mode="calc", th="Problem-solving")
    a, b, c = ch([(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15)]); k = ch([100, 50, 20])
    return Q(sk, 5, f"{nm()} walks {nf(a * k)} m east and then {nf(b * k)} m south along the roads to school. How many metres less would they walk by going straight across a park from home to school?", (a + b - c) * k,
             [(c * k, "gave the straight distance"), ((a + b) * k, "gave the road distance"), ((b - a) * k, "subtracted the two roads")],
             f"Straight distance = √({a * k}² + {b * k}²) = {c * k} m. Roads = {(a + b) * k} m. Saving = {(a + b - c) * k} m.", "Use Pythagoras for the short cut.", steps="Multi-step", mode="any", th="Problem-solving", typed=True)

def y9_m05(L):
    sk = "Y9-M-05"
    if L == 1:
        a = ri(30, 140)
        if a % 2: a += 1
        return Q(sk, 1, f"An isosceles triangle has an angle of {a}° between its equal sides. What is the size of each of the other angles?", f"{(180 - a) // 2}°",
                 [(f"{180 - a}°", "did not halve"), (f"{a // 2}°", "halved the given angle"), (f"{(360 - a) // 2}°", "used 360°")],
                 f"(180° - {a}°) ÷ 2 = {(180 - a) // 2}°.", "", mode="any", th="Fluency")
    n = ch([5, 6, 7, 8, 9, 10, 12])
    name = {5: "pentagon", 6: "hexagon", 7: "heptagon", 8: "octagon", 9: "nonagon", 10: "decagon", 12: "dodecagon"}[n]
    S = (n - 2) * 180
    if L == 2:
        return Q(sk, 2, f"What is the sum of the interior angles of a {name}?", f"{nf(S)}°", [(f"{nf(n * 180)}°", "used n × 180°"), (f"{nf((n - 1) * 180)}°", "used (n - 1) × 180°"), ("360°", "gave the exterior angle sum")],
                 f"A {name} can be split into {n - 2} triangles from one corner: {n - 2} × 180° = {nf(S)}°.", "Split it into triangles from one vertex.", mode="any", typed=R.random() < .4)
    if L == 3:
        if S % n: return None
        return Q(sk, 3, f"What is the size of each interior angle of a regular {name}?", f"{nf(S / n)}°", [(f"{nf(360 / n)}°", "found the exterior angle"), (f"{nf(S)}°", "gave the angle sum"), (f"{nf(180 * n / (n + 2))}°" if 180 * n % (n + 2) == 0 else f"{nf(S / n + 10)}°", "made a working mistake")],
                 f"Angle sum = {S}°. {S}° ÷ {n} = {nf(S / n)}°.", "", steps="Multi-step", mode="any")
    if L == 4:
        a = ri(40, 140)
        if a == 90: return None
        kind = ch(["co-interior", "alternate"])
        ans = 180 - a if kind == "co-interior" else a
        pic = parallel_pic(a if a < 90 else 180 - a)
        if kind == "alternate":
            return Q(sk, 4, "The two horizontal lines are parallel. Find x.", f"{a if a < 90 else 180 - a}°", [(f"{180 - (a if a < 90 else 180 - a)}°", "thought the angles were co-interior"), (f"{90 - (a if a < 90 else 180 - a)}°", "used 90°"), (f"{360 - (a if a < 90 else 180 - a)}°", "used 360°")],
                     "Alternate angles between parallel lines are equal.", "Look for a Z shape.", mode="any", th="Reasoning", dg="Parallel lines", pic=pic)
        return Q(sk, 4, f"Two parallel lines are cut by a transversal. Two co-interior angles are {a}° and x. Find x.", f"{ans}°", [(f"{a}°", "thought co-interior angles are equal"), (f"{360 - a}°", "used 360°"), (f"{abs(90 - a) if a != 90 else 45}°", "used 90°")],
                 f"Co-interior angles add to 180°: x = 180° - {a}° = {ans}°.", "", mode="any", th="Reasoning")
    a, b = ri(30, 80), ri(30, 80)
    return Q(sk, 5, f"In a triangle two interior angles are {a}° and {b}°. One side is extended. What is the exterior angle next to the third angle?", f"{a + b}°",
             [(f"{180 - a - b}°", "found the third interior angle"), (f"{360 - a - b}°", "used 360°"), (f"{abs(a - b)}°", "subtracted the angles")],
             f"The exterior angle equals the sum of the two opposite interior angles: {a}° + {b}° = {a + b}°.", "", mode="any", th="Reasoning")

def y9_m06(L):
    sk = "Y9-M-06"
    if L == 1:
        s = ri(8 * 60, 11 * 60 + 50); d = ri(95, 150); e = s + d
        return Q(sk, 1, f"A concert starts at {t12(s)} and runs for {d} minutes. What time does it finish?", t12(e), [(t12(e + 720) if e < 720 else t12(e - 720), "mixed up am and pm"), (t12(s + d // 100 * 60 + d % 100), "treated the minutes like hours and minutes"), (t12(e - 60), "left out an hour")],
                 f"{d} minutes = {dur(d)}. {t12(s)} + {dur(d)} = {t12(e)}.", "Change the minutes to hours and minutes.", mode="any", sort=False)
    if L == 2:
        sp, t = ri(40, 110), ch([1.5, 2, 2.5, 3, 0.5, 4])
        return Q(sk, 2, f"A car travels {nf(sp * t)} km in {nf(t)} hours. What is its average speed?", f"{sp} km/h", [(f"{nf(sp * t * t)} km/h", "multiplied by the time"), (f"{nf(round(t / (sp * t), 3))} km/h", "divided time by distance"), (f"{nf(sp * t - t)} km/h", "subtracted")],
                 f"Speed = distance ÷ time = {nf(sp * t)} ÷ {nf(t)} = {sp} km/h.", "", mode="any", th="Fluency")
    if L == 3:
        sp = ch([60, 80, 90, 100, 75]); dist = sp * ri(3, 11) // 2 + ch([0, sp // 4])
        t = dist / sp; h = int(t); m = round((t - h) * 60)
        return Q(sk, 3, f"How long does it take to drive {dist} km at an average speed of {sp} km/h?", dur(h * 60 + m),
                 [(f"{h} h {round((t - h) * 100)} min" if round((t - h) * 100) != m else dur(h * 60 + m + 10), "read the decimal part as minutes"), (dur(h * 60), "left out the minutes"), (dur(h * 60 + m + 60), "added an extra hour")],
                 f"Time = {dist} ÷ {sp} ≈ {t:.2f} h. {t - h:.2f} h × 60 ≈ {m} min, so about {dur(h * 60 + m)}.", "0.5 h = 30 minutes.", steps="Multi-step", mode="calc", sort=False)
    if L == 4:
        kmh = ch([36, 54, 72, 90, 108, 18])
        return Q(sk, 4, f"A train travels at {kmh} km/h. What is this in metres per second?", f"{nf(kmh / 3.6)} m/s", [(f"{nf(kmh * 3.6)} m/s", "multiplied by 3.6"), (f"{nf(kmh * 1000 / 60)} m/s", "changed to metres per minute"), (f"{nf(kmh / 60)} m/s", "divided by 60 only")],
                 f"{kmh} km/h = {kmh * 1000} m per 3600 s = {nf(kmh / 3.6)} m/s.", "1 km/h = 1000 m ÷ 3600 s.", steps="Multi-step", mode="calc")
    d1, s1, d2, s2 = ri(2, 6) * 30, 60, ri(2, 6) * 20, 40
    T = d1 / s1 + d2 / s2; av = (d1 + d2) / T
    if av != round(av, 1): return None
    return Q(sk, 5, f"{nm()} drives {d1} km at {s1} km/h, then {d2} km at {s2} km/h. What is the average speed for the whole trip?", f"{nf(round(av, 1))} km/h",
             [(f"{(s1 + s2) // 2} km/h", "averaged the two speeds"), (f"{nf(round((d1 + d2) / 2, 1))} km/h", "halved the distance"), (f"{nf(round(T, 2))} km/h", "gave the total time")],
             f"Time = {d1}/{s1} + {d2}/{s2} = {T:g} h. Average speed = {d1 + d2} ÷ {T:g} = {nf(round(av, 1))} km/h.", "Average speed = total distance ÷ total time.", steps="Multi-step", mode="calc", th="Problem-solving")

# ---------------- Year 9 space ----------------
def y9_s01(L):
    sk = "Y9-S-01"
    if L == 1:
        x, y = ri(-5, 5), ri(-5, 5); d = ri(2, 6); dirn = ch(["up", "down", "left", "right"])
        nx, ny = x + (d if dirn == "right" else -d if dirn == "left" else 0), y + (d if dirn == "up" else -d if dirn == "down" else 0)
        ox, oy = x + (-d if dirn == "right" else d if dirn == "left" else 0), y + (-d if dirn == "up" else d if dirn == "down" else 0)
        sx, sy = (x + (d if dirn in ("up", "down") else 0) * (1 if dirn == "up" else -1), y + (d if dirn in ("left", "right") else 0) * (1 if dirn == "right" else -1))
        return Q(sk, 1, f"Point P ({x}, {y}) is translated {d} units {dirn}. What are the coordinates of its image?", f"({nx}, {ny})",
                 [(f"({ox}, {oy})", "moved the wrong way"), (f"({sx}, {sy})", "changed the wrong coordinate"), (f"({nx + 1}, {ny + 1})", "counted squares wrongly")],
                 f"Moving {dirn} changes the {'y' if dirn in ('up', 'down') else 'x'}-coordinate by {d}: ({nx}, {ny}).", "", mode="any", th="Fluency", sort=False)
    if L == 2: return relabel(y7_s02(5), sk, 2)
    if L == 3:
        x, y = ri(1, 6) * ch([-1, 1]), ri(1, 6) * ch([-1, 1]); dirn = ch(["clockwise", "anticlockwise"])
        if abs(x) == abs(y): return None
        ans = (y, -x) if dirn == "clockwise" else (-y, x); other = (-y, x) if dirn == "clockwise" else (y, -x)
        return Q(sk, 3, f"Point ({x}, {y}) is rotated 90° {dirn} about the origin. Where is its image?", f"({ans[0]}, {ans[1]})",
                 [(f"({other[0]}, {other[1]})", "rotated the other way"), (f"({-x}, {-y})", "rotated 180°"), (f"({y}, {x})", "swapped without changing a sign")],
                 f"A 90° {dirn} turn about the origin takes (x, y) to {'(y, -x)' if dirn == 'clockwise' else '(-y, x)'}: ({ans[0]}, {ans[1]}).", "Sketch it on a grid.", mode="any", th="Reasoning", sort=False)
    if L == 4:
        P = (ri(-3, 1), ri(-3, 1)); u = (ri(2, 5), ri(0, 2)); v = (ri(0, 2), ri(2, 4))
        A, B, D = P, (P[0] + u[0], P[1] + u[1]), (P[0] + v[0], P[1] + v[1]); C = (B[0] + v[0], B[1] + v[1])
        w = [(f"({C[0]}, {C[1] - 1})", "did not keep opposite sides parallel"), (f"({B[0] - v[0]}, {B[1] - v[1]})", "moved the wrong way"), (f"({C[1]}, {C[0]})", "swapped x and y")]
        return Q(sk, 4, f"Three corners of a parallelogram ABCD are A({A[0]}, {A[1]}), B({B[0]}, {B[1]}) and D({D[0]}, {D[1]}). What are the coordinates of C?", f"({C[0]}, {C[1]})", w,
                 f"From A to D is {v[0]} across and {v[1]} up. Do the same from B: C = ({C[0]}, {C[1]}).", "Opposite sides are parallel and equal.", mode="any", th="Reasoning", sort=False)
    a, b, c = ch([(3, 4, 5), (6, 8, 10), (5, 12, 13)]); x1, y1 = ri(-4, 2), ri(-4, 2); sx, sy = ch([-1, 1]), ch([-1, 1])
    x2, y2 = x1 + sx * a, y1 + sy * b
    return Q(sk, 5, f"What is the distance between the points ({x1}, {y1}) and ({x2}, {y2})?", c, [(a + b, "added the horizontal and vertical distances"), (a * a + b * b, "forgot the square root"), (abs(b - a), "subtracted")],
             f"Across {a}, up/down {b}. Distance = √({a}² + {b}²) = {c}.", "Draw a right-angled triangle.", steps="Multi-step", mode="any", th="Problem-solving", typed=R.random() < .4)

def y9_s03(L):
    sk = "Y9-S-03"
    if L == 1:
        sc = ch([25000, 50000, 20000, 100000]); cm = ri(2, 12)
        km = cm * sc / 100000
        return Q(sk, 1, f"A map has a scale of 1 : {nf(sc)}. Two places are {cm} cm apart on the map. What is the real distance?", f"{nf(km)} km",
                 [(f"{nf(km * 10)} km", "converted to km wrongly"), (f"{nf(km / 10)} km", "converted to km wrongly"), (f"{nf(cm * sc)} km", "did not convert cm to km")],
                 f"{cm} × {nf(sc)} = {nf(cm * sc)} cm = {nf(km)} km.", "100 000 cm = 1 km.", steps="Multi-step", mode="calc")
    if L in (2, 3):
        k = ch([1.5, 2, 2.5, 3, 4]); a, b = ri(3, 9), ri(4, 12)
        return Q(sk, L, f"Triangle B is an enlargement of triangle A. A side of {a} cm in triangle A matches a side of {nf(a * k)} cm in triangle B. Another side of triangle A is {b} cm. How long is the matching side in triangle B?", f"{nf(b * k)} cm",
                 [(f"{nf(b + a * k - a)} cm", "added the difference instead of multiplying"), (f"{nf(round(b / k, 2))} cm", "divided by the scale factor"), (f"{nf(a * k)} cm", "used the wrong side")],
                 f"Scale factor = {nf(a * k)} ÷ {a} = {nf(k)}. {b} × {nf(k)} = {nf(b * k)} cm.", "Find the scale factor first.", steps="Multi-step", mode="calc", th="Understanding")
    if L == 4:
        h1, s1 = ch([1.5, 1.6, 1.8, 2]), ch([2, 2.4, 3, 1.2]); k = ri(4, 12); s2 = s1 * k
        return Q(sk, 4, f"At the same time of day, a {nf(h1)} m post casts a shadow {nf(s1)} m long and a tree casts a shadow {nf(s2)} m long. How tall is the tree?", f"{nf(h1 * k)} m",
                 [(f"{nf(round(s2 / h1, 2))} m", "divided the wrong way"), (f"{nf(h1 + s2 - s1)} m", "added the difference"), (f"{nf(s2)} m", "gave the shadow length")],
                 f"The shadows are {nf(s2)} ÷ {nf(s1)} = {k} times as long, so the tree is {k} × {nf(h1)} = {nf(h1 * k)} m.", "The triangles are similar.", steps="Multi-step", mode="calc", th="Problem-solving")
    k = ch([2, 3]); V = ri(10, 60)
    return Q(sk, 5, f"A model car is enlarged so that every length is {k} times as long. The small model holds {V} mL of paint inside. How much will the enlarged model hold?", f"{V * k ** 3} mL",
             [(f"{V * k} mL", "multiplied by the scale factor"), (f"{V * k * k} mL", "squared the scale factor"), (f"{V * 3 * k} mL", "multiplied by 3 × the scale factor")],
             f"Volume grows by {k}³ = {k ** 3}. {V} × {k ** 3} = {V * k ** 3} mL.", "Lengths × k, areas × k², volumes × k³.", mode="nc", th="Reasoning")

# ---------------- Year 9 statistics and probability ----------------
def y9_d01(L):
    sk = "Y9-D-01"
    if L == 1:
        return relabel(y7_d02(4), sk, 1)
    if L == 2:
        return relabel(y7_d02(3), sk, 2)
    if L == 3:
        return relabel(y7_d02(5), sk, 3)
    if L == 4:
        mean, med = ri(30, 45), None; med = mean - ri(2, 6); new = mean + ri(10, 20)
        stmts = [("The mean increases and the median increases or stays the same.", True), ("The mean stays the same and the median increases.", False),
                 ("The mean decreases and the median increases.", False), ("Both the mean and the median decrease.", False)]
        return Q(sk, 4, f"At a company the mean age of the workers is {mean} and the median age is {med}. A new worker aged {new} joins. Which of these must be true?", stmts[0][0],
                 [(s, "did not think about how one larger value changes each measure") for s, _ in stmts[1:]],
                 f"{new} is above the mean, so the mean goes up. It is above the median, so the median moves up or stays the same.", "", mode="any", th="Reasoning", sort=False)
    stems = sorted(R.sample(range(1, 6), 3)); data = sorted(10 * s + ri(0, 9) for s in stems for _ in range(ri(2, 4)))
    rows = [[str(s), " ".join(str(v % 10) for v in data if v // 10 == s)] for s in stems]
    pic = table_svg(["Stem", "Leaf"], rows, "Stem-and-leaf plot")
    rng = data[-1] - data[0]; n = len(data)
    med = (data[(n - 1) // 2] + data[n // 2]) / 2
    return Q(sk, 5, f"The stem-and-leaf plot shows {n} test scores (stem = tens, leaf = ones). What is the median score?", nf(med),
             [(nf(rng), "found the range"), (nf(round(sum(data) / n, 1)), "found the mean"), (nf(data[n // 2 + 1] if n // 2 + 1 < n else data[0]), "counted to the wrong position")],
             f"In order there are {n} scores. The middle {'value is' if n % 2 else 'two values are'} {data[(n - 1) // 2]}{'' if n % 2 else ' and ' + str(data[n // 2])}, so the median is {nf(med)}.", "Leaves are already in order.", steps="Multi-step", mode="any", dg="Stem-and-leaf plot", pic=pic)

def y9_p01(L):
    sk = "Y9-P-01"
    if L == 1:
        f = ch([6, 12, 8, 10]); facs = [d for d in range(1, 7) if f % d == 0]
        p = F(len(facs), 6)
        return Q(sk, 1, f"A normal dice is rolled. What is the probability that the number on the top face is a factor of {f}?", fr(p, False),
                 [(fr(F(6 - len(facs), 6), False) if 6 - len(facs) else "0", "found numbers that are not factors"), (fr(F(len(facs) - 1, 6), False) if len(facs) > 1 else "1/2", f"missed a factor ({', '.join(map(str, facs))})"), (f"1/{f}", f"used {f} as the number of outcomes")],
                 f"Factors of {f} on a dice: {', '.join(map(str, facs))}. That is {len(facs)} out of 6 = {fr(p, False)}.", "", mode="any", th="Fluency", sort=False)
    if L == 2:
        k = ch([2, 3])
        return Q(sk, 2, f"{k} fair coins are tossed. What is the probability that they all show tails?", f"1/{2 ** k}", [(f"1/{k}", f"thought there are only {k} outcomes"), ("1/2", "thought each coin is enough"), (f"1/{2 * k}", "added the outcomes")],
                 f"There are {2 ** k} equally likely outcomes and only one is all tails: 1/{2 ** k}.", "List the outcomes: HH, HT, ...", mode="any", sort=False)
    if L == 3:
        s = ri(4, 10); ways = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == s)
        p = F(ways, 36)
        return Q(sk, 3, f"Two normal dice are rolled and the numbers are added. What is the probability of a total of {s}?", fr(p, False),
                 [(f"1/11", "thought all 11 totals are equally likely"), (f"{ways}/12", "used 12 outcomes"), (fr(F(ways + 1, 36), False), "counted one way too many")],
                 f"There are 36 equally likely pairs. {ways} of them add to {s}: {fr(p, False)}.", "Make a 6 by 6 table.", steps="Multi-step", mode="any", th="Reasoning", sort=False)
    if L == 4:
        t = ch([20, 25, 40, 50]); pr = ch([10, 20, 40, 60, 80]); r = t * pr // 100
        return Q(sk, 4, f"A bag contains {t} beads that are either red or yellow. The probability of taking a red bead is {pr}%. What is the probability of taking a yellow bead?", f"{100 - pr}%",
                 [(f"{pr}%", "gave the probability of red"), (f"{t - r}%", "gave the number of yellow beads"), (f"{100 - r}%", "subtracted the number of red beads from 100")],
                 f"P(yellow) = 100% - {pr}% = {100 - pr}%.", "", mode="nc", th="Understanding")
    mx = 7
    return Q(sk, 5, "A spinner with the numbers 1 to 6 (equal sections) is spun twice and the two numbers are added. Which total is most likely?", str(mx), [("12", "thought bigger totals are more likely"), ("6", "picked the biggest number on the spinner"), ("2", "picked the smallest total")],
             "7 can be made 6 ways (1+6, 2+5, 3+4, 4+3, 5+2, 6+1), more than any other total.", "", mode="any", th="Reasoning", sort=False)

def venn_pic(A, B, a, both, b, out=None):
    body = (f'<circle cx="120" cy="110" r="80" fill="{TL}" fill-opacity=".8" stroke="{INK}" stroke-width="2.5"/>' + f'<circle cx="210" cy="110" r="80" fill="{YLL}" fill-opacity=".7" stroke="{INK}" stroke-width="2.5"/>'
            + text(80, 24, A, 15, weight=700) + text(250, 24, B, 15, weight=700) + text(85, 116, str(a), 18, weight=700) + text(165, 116, str(both), 18, weight=700) + text(245, 116, str(b), 18, weight=700))
    if out is not None: body = rect(10, 8, 310, 210, "none", INK, 2) + body + text(290, 205, str(out), 18, weight=700)
    return svg(330, 226, body, f"Venn diagram: {A} only {a}, both {both}, {B} only {b}" + (f", neither {out}" if out is not None else ""))

def y9_p02(L):
    sk = "Y9-P-02"
    A, B = ch([("music", "drama"), ("soccer", "netball"), ("swimming", "tennis"), ("cats", "dogs")])
    a, both, b, out = ri(5, 20), ri(2, 9), ri(5, 20), ri(1, 9)
    tot = a + both + b + out
    pic = venn_pic(A, B, a, both, b, out)
    if L in (1, 2):
        return Q(sk, L, f"The Venn diagram shows the {tot} people in a group. How many people like {A} or {B} but not both?", a + b,
                 [(a + both + b, "included those who like both"), (both, "gave the number who like both"), (a, f"counted only {A}")],
                 f"Only {A}: {a}. Only {B}: {b}. Total: {a + b}.", "Leave out the overlap.", mode="any", dg="Venn diagram", pic=pic, typed=R.random() < .4)
    if L == 3:
        return Q(sk, 3, f"The Venn diagram shows {tot} people. One person is chosen at random. What is the probability they like {A}?", fr(F(a + both, tot), False),
                 [(fr(F(a, tot), False), "left out the overlap"), (fr(F(a + both, tot - out), False), "left out the people outside the circles"), (fr(F(a + both, b + both), False), f"divided by the number who like {B}")],
                 f"{A.capitalize()}: {a} + {both} = {a + both} out of {tot} = {fr(F(a + both, tot), False)}.", "", mode="any", dg="Venn diagram", pic=pic, sort=False)
    if L == 4:
        m1, m2, w1, w2 = ri(8, 25), ri(20, 45), ri(5, 20), ri(25, 50)
        pic = table_svg(["", "Left-handed", "Right-handed", "Total"], [["Men", m1, m2, m1 + m2], ["Women", w1, w2, w1 + w2], ["Total", m1 + w1, m2 + w2, m1 + m2 + w1 + w2]], "Two-way table of handedness")
        p = round(m1 / (m1 + m2), 2)
        return Q(sk, 4, "A man is chosen at random from the people in the table. What is the probability that he is left-handed? Round to two decimal places.", f"{p:.2f}",
                 [(f"{m1 / (m1 + m2 + w1 + w2):.2f}", "divided by everyone, not just the men"), (f"{m1 / (m1 + w1):.2f}", "divided by all left-handed people"), (f"{1 - p:.2f}", "found right-handed")],
                 f"There are {m1 + m2} men and {m1} are left-handed. {m1} ÷ {m1 + m2} ≈ {p:.2f}.", "Only look at the men's row.", mode="calc", dg="Two-way table", pic=pic)
    pic = venn_pic(A, B, a, both, b)
    tot = a + both + b
    p = round(both / tot, 3)
    return Q(sk, 5, f"{tot} people were asked about {A} and {B}. The results are in the Venn diagram. What is the probability that a person chosen at random likes both? Round to three decimal places.", f"{p:.3f}",
             [(f"{both / (tot + both):.3f}", "counted the overlap twice in the total"), (f"{(a + b) / tot:.3f}", "found exactly one"), (f"{both / max(a, b):.3f}", "divided by one circle only")],
             f"Both = {both}. {both} ÷ {tot} ≈ {p:.3f}.", "", mode="calc", dg="Venn diagram", pic=pic)

Y9_SKILLS = {
    "Y9-N-01": ("Integers: all four operations with negative numbers", "AC9M7N08"),
    "Y9-N-02": ("Powers, square roots, index laws and prime factors", "AC9M7N02, AC9M8N01"),
    "Y9-N-03": ("Scientific notation and very large or small numbers", "AC9M9N01"),
    "Y9-N-04": ("Calculating with fractions", "AC9M7N06"),
    "Y9-N-05": ("Percentages: GST, percentage change and successive changes", "AC9M8N04"),
    "Y9-N-06": ("Ratios, rates and direct proportion", "AC9M7N09, AC9M8N05"),
    "Y9-N-07": ("Decimals, rounding and recurring decimals", "AC9M8N02"),
    "Y9-N-08": ("Money: pay, simple interest and GST", "AC9M8N06"),
    "Y9-N-09": ("Estimating and checking", "AC9M8N06"),
    "Y9-A-01": ("Simplifying, expanding and factorising expressions", "AC9M8A01"),
    "Y9-A-02": ("Solving linear equations", "AC9M8A02"),
    "Y9-A-03": ("Substituting into and rearranging formulas", "AC9M7A02, AC9M8A03"),
    "Y9-A-04": ("Linear relations: points, gradient, rules and graphs", "AC9M8A04"),
    "Y9-A-05": ("Patterns and sequences", "AC9M7A03"),
    "Y9-M-01": ("Area of parallelograms, trapeziums and composite shapes; area units", "AC9M8M01"),
    "Y9-M-02": ("Circles: circumference and area", "AC9M8M02, AC9M8M03"),
    "Y9-M-03": ("Volume and capacity of prisms and cylinders", "AC9M8M04"),
    "Y9-M-04": ("Pythagoras' theorem", "AC9M9M01"),
    "Y9-M-05": ("Angles: parallel lines, triangles and polygons", "AC9M7M04, AC9M7SP02"),
    "Y9-M-06": ("Time, speed and rates", "AC9M8M05"),
    "Y9-S-01": ("Transformations and coordinates", "AC9M8SP02, AC9M8SP03"),
    "Y9-S-02": ("3D objects, nets and views", "AC9M7SP01"),
    "Y9-S-03": ("Scale, similarity and enlargement", "AC9M9SP01"),
    "Y9-D-01": ("Mean, median, mode, range and data displays", "AC9M8ST02, AC9M8ST03"),
    "Y9-D-02": ("Reading graphs and tables", "AC9M8ST03"),
    "Y9-P-01": ("Probability of single and two-step events", "AC9M8P01, AC9M8P02"),
    "Y9-P-02": ("Venn diagrams and two-way tables", "AC9M8P02"),
    "Y9-P-03": ("Relative frequency and expected results", "AC9M8P03"),
}
Y9_T = [y9_n01, y9_n02, y9_n03, y9_n04, y9_n05, y9_n06, y9_n07, y9_n08, y9_n09, y9_a01, y9_a02, y9_a03, y9_a04, y9_a05,
        y9_m01, y9_m02, y9_m03, y9_m04, y9_m05, y9_m06, y9_s01, y9_s03, y9_d01, y9_p01, y9_p02]

# Link items: Year 7 question types re-used at the easy end of Year 9 (as Year 5 re-uses Year 3)
Y7TO9 = {"Y7-N-01": "Y9-N-07", "Y7-N-02": "Y9-N-01", "Y7-N-03": "Y9-N-02", "Y7-N-04": "Y9-N-04", "Y7-N-05": "Y9-N-04", "Y7-N-06": "Y9-N-04",
         "Y7-N-07": "Y9-N-07", "Y7-N-08": "Y9-N-05", "Y7-N-09": "Y9-N-07", "Y7-N-10": "Y9-N-09", "Y7-N-11": "Y9-N-09", "Y7-N-12": "Y9-N-01",
         "Y7-N-13": "Y9-N-08", "Y7-N-14": "Y9-N-06", "Y7-A-01": "Y9-A-05", "Y7-A-02": "Y9-A-02", "Y7-A-03": "Y9-A-03", "Y7-M-01": "Y9-M-03",
         "Y7-M-02": "Y9-M-01", "Y7-M-03": "Y9-M-03", "Y7-M-04": "Y9-M-06", "Y7-M-05": "Y9-M-05", "Y7-S-01": "Y9-S-02", "Y7-S-02": "Y9-S-01",
         "Y7-S-03": "Y9-S-01", "Y7-S-04": "Y9-S-03", "Y7-S-05": "Y9-M-05", "Y7-D-01": "Y9-D-02", "Y7-D-02": "Y9-D-01", "Y7-P-01": "Y9-P-01", "Y7-P-02": "Y9-P-03"}
def link(fn, L7, L9):
    def f(L):
        q = fn(L7)
        if not q: return None
        q = dict(q); q["link"] = q["sk"]; q["sk"] = Y7TO9[q["sk"]]; q["d"] = L9
        return q
    f.__name__ = f"link_{fn.__name__}_{L7}"
    return f
Y9_X = [(link(fn, L7, max(1, L7 - 3)), [max(1, L7 - 3)]) for fn in Y7_T for L7 in (4, 5)] + \
       [(link(fn, Ls[0], max(1, Ls[0] - 3)), [max(1, Ls[0] - 3)]) for fn, Ls in Y7_X if Ls[0] >= 4] + \
       [(link(y7_d01, L7, L7 - 2), [L7 - 2]) for L7 in (3, 4, 5)] + [(link(y7_p02, L7, L7 - 2), [L7 - 2]) for L7 in (3, 4, 5)] + \
       [(link(y7_s01, L7, L7 - 1), [L7 - 1]) for L7 in (2, 3, 4, 5)] + [(link(y7x_dotplot, 4, 2), [2]), (link(y7x_expected, 4, 3), [3]), (link(y7x_prob_pct, 4, 3), [3])]
