import random, math
from fractions import Fraction as F

R = random.Random(2027)
NAMES = ["Ava","Liam","Mia","Noah","Aisha","Jack","Priya","Lucas","Zara","Kai","Mei","Oliver","Sofia","Arjun",
         "Chloe","Tom","Leila","Ethan","Nia","Hamish","Yusuf","Grace","Ruby","Sam","Anh","Matilda","Jai","Isla",
         "Omar","Hana","Billy","Tahlia","Ravi","Lola","Finn","Amira","Henry","Kiara","Leo","Ivy"]
def nm(): return R.choice(NAMES)
def nm2():
    a, b = R.sample(NAMES, 2); return a, b

def money(c):
    return f"${c//100}.{c%100:02d}" if c >= 100 else f"{c} cents"
def dollars(c):
    return f"${c//100}.{c%100:02d}"

def mc(correct, wrong, unit=""):
    """wrong: list of (value, label). Returns options list or None if clash."""
    seen = {str(correct)}
    opts = [(str(correct), "")]
    for v, l in wrong:
        if str(v) in seen: continue
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v < 0: continue
        seen.add(str(v)); opts.append((str(v), l))
    return opts if len(opts) >= 4 else None

def numkey(s):
    import re
    m = re.match(r"^\$?(-?\d+(?:\.\d+)?)", s.replace(",", "").replace(" ", ""))
    if "/" in s and " " not in s.strip():
        try: return float(F(s.split()[0]))
        except Exception: pass
    return float(m.group(1)) if m else None

def Q(skill, diff, steps, text, correct, wrong=None, expl="", hint="", diagram="", typed=False, typed_wrong="", order=True, unit=""):
    d = dict(skill=skill, diff=diff, steps=steps, text=text, expl=expl, hint=hint, diagram=diagram)
    if typed:
        d.update(fmt="Typed answer", answer=str(correct), options=[], typed_wrong=typed_wrong)
        return d
    opts = mc(correct, wrong)
    if opts is None: return None
    opts = opts[:4] if len(opts) > 4 else opts
    if order and all(numkey(o[0]) is not None for o in opts):
        opts.sort(key=lambda o: numkey(o[0]))
    elif not order:
        R.shuffle(opts)
    if unit:
        opts = [(f"{v} {unit}", l) for v, l in opts]; correct = f"{correct} {unit}"
    d.update(fmt="Multiple choice", answer=str(correct), options=opts)
    return d

ONES = "zero one two three four five six seven eight nine".split()
TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def words(n):
    if n < 10: return ONES[n]
    if n < 20: return TEENS[n-10]
    if n < 100: return TENS[n//10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    if n < 1000:
        h, r = divmod(n, 100)
        return ONES[h] + " hundred" + ("" if r == 0 else " and " + words(r))
    t, r = divmod(n, 1000)
    if r == 0: return words(t) + " thousand"
    return words(t) + " thousand" + (" and " if r < 100 else " ") + words(r)

# ---------------- YEAR 3 ----------------
def y3_n01():
    x = R.randint(120, 880)
    k = R.choice([10, 100])
    w = [(x+1, "added 1 instead of %d" % k), (x+(110-k), "changed the wrong place value"), (x-k, "took away instead of adding")]
    return Q("Y3-N-01", 1, "One-step", f"What number is {k} more than {x}?", x+k, w,
             f"{k} more than {x} changes the {'tens' if k==10 else 'hundreds'} digit: {x} + {k} = {x+k}.", "Which place value changes when you add %d?" % k)

def y3_n02():
    t = R.randint(0, 2)
    if t == 0:
        h, o = R.randint(2, 9), R.randint(1, 9)
        n = h*100 + o
        return Q("Y3-N-02", 2, "One-step", f"Which number is {words(n)}?", n,
                 [(h*10+o, "left out the zero placeholder"), (h*1000+o, "wrote 'hundred' as two zeros then added the ones"), (h*100+o*10, "put the ones in the tens place")],
                 f"{words(n).capitalize()} has {h} hundreds, 0 tens and {o} ones: {n}.", "How many tens are there?")
    if t == 1:
        h, te, o = R.sample(range(1, 10), 3)
        n = h*100 + te*10 + o
        return Q("Y3-N-02", 1, "One-step", f"In the number {n}, what is the value of the {te}?", te*10,
                 [(te, "gave the digit, not its value"), (te*100, "used the hundreds place"), (h*10+te, "read the first two digits")],
                 f"The {te} is in the tens place, so it is worth {te} tens = {te*10}.", "Which column is the digit in?")
    h, te, o = R.randint(1, 9), R.randint(1, 9), R.randint(1, 9)
    n = h*100+te*10+o
    return Q("Y3-N-02", 1, "One-step", f"{h} hundreds + {te} tens + {o} ones = ?", n,
             [(h+te+o, "added the digits"), (o*100+te*10+h, "wrote the digits in reverse order"), (h*100+o*10+te, "swapped tens and ones")],
             f"{h} hundreds = {h*100}, {te} tens = {te*10}, {o} ones = {o}. Together: {n}.")

def y3_n03():
    th, te, o = R.randint(2, 9), R.randint(1, 9), 0
    n = th*1000 + te*10
    return Q("Y3-N-03", 3, "One-step", f"Which number is {words(n)}?", n,
             [(th*100+te*10, "left out the zero for the hundreds"), (th*1000+te*100, "put the tens in the hundreds place"), (th*10000+te*10, "wrote 'thousand' as four zeros")],
             f"{th} thousands, 0 hundreds, {te} tens, 0 ones: {n}.", "How many hundreds are there?")

CTX_ADD = [("books on a shelf", "more books"), ("shells in a bucket", "more shells"), ("stickers", "more stickers"), ("marbles", "more marbles"), ("points in a game", "more points")]
def y3_n04():
    while True:
        a, b = R.randint(15, 68), R.randint(12, 29)
        if a % 10 + b % 10 >= 10 and a + b < 100: break
    n = nm(); thing, more = R.choice(CTX_ADD)
    concat = int(f"{a//10+b//10}{a%10+b%10}")
    return Q("Y3-N-04", 2, "One-step", f"{n} has {a} {thing}. {n} gets {b} {more}. How many {thing.split(' ')[0]} does {n} have now?", a+b,
             [(a+b-10, "forgot to carry the ten"), (concat, "wrote the tens total and ones total side by side"), (abs(a-b), "subtracted instead of adding")],
             f"{a} + {b}: ones {a%10} + {b%10} = {a%10+b%10}, carry the ten. Tens: {a//10} + {b//10} + 1 = {a//10+b//10+1}. Answer {a+b}.", "Add the ones first.")

def naive_sub(a, b):
    sa, sb = str(a), str(b).rjust(len(str(a)), "0")
    return int("".join(str(abs(int(x)-int(y))) for x, y in zip(sa, sb)))

CTX_SUB = [("icy poles in the canteen", "sold"), ("pages in a book", "has read"), ("seats in the hall", "filled"), ("pencils in a box", "gave out"), ("apples on a tree", "picked")]
def y3_n05():
    while True:
        a, b = R.randint(41, 95), R.randint(16, 39)
        if a % 10 < b % 10 and a - b > 10: break
    thing, verb = R.choice(CTX_SUB); n = nm()
    if verb == "has read":
        text = f"A book has {a} pages. {n} has read {b} pages. How many pages are left to read?"
    else:
        text = f"There are {a} {thing}. {n} {verb} {b}. How many are left?"
    return Q("Y3-N-05", 2, "One-step", text, a-b,
             [(naive_sub(a, b), "took the smaller digit from the larger instead of regrouping"), (a-b-10, "took away an extra ten when regrouping"), (a+b, "added instead of subtracting")],
             f"{a} − {b}: can't take {b%10} from {a%10}, so swap a ten for ten ones: {a%10+10} − {b%10} = {(a-b)%10}. Tens: {a//10-1} − {b//10} = {(a-b)//10}. Answer {a-b}.", "Can you take the ones away without regrouping?")

def y3_n06():
    if R.random() < .5:
        while True:
            a, b = R.randint(215, 678), R.randint(128, 299)
            if a % 10 + b % 10 >= 10 and a + b < 1000: break
        return Q("Y3-N-06", 3, "One-step", f"{a} + {b} = ?", a+b,
                 [(a+b-10, "forgot to carry"), (a+b+100, "carried into the hundreds by mistake"), (a-b, "subtracted")],
                 f"Add ones, then tens, then hundreds, carrying when a column reaches 10 or more. {a} + {b} = {a+b}.")
    while True:
        a, b = R.randint(400, 950), R.randint(120, 380)
        if a % 10 < b % 10: break
    return Q("Y3-N-06", 3, "One-step", f"{a} − {b} = ?", a-b,
             [(naive_sub(a, b), "took the smaller digit from the larger"), (a-b-10, "took away an extra ten"), (a+b, "added")],
             f"Regroup a ten into ones when the ones can't be subtracted. {a} − {b} = {a-b}.")

GROUPS = [("bags", "apples"), ("boxes", "pencils"), ("plates", "biscuits"), ("teams", "players"), ("vases", "flowers"), ("packets", "stickers"), ("rows", "chairs")]
def y3_n07():
    a, b = R.randint(2, 6), R.choice([2, 3, 4, 5, 10])
    g, t = R.choice(GROUPS)
    if R.random() < .6:
        return Q("Y3-N-07", 2, "One-step", f"There are {a} {g}. Each has {b} {t}. How many {t} are there altogether?", a*b,
                 [(a+b, "added the numbers instead of multiplying"), (a*b-b, "counted one group short"), (a*b+b, "counted one group too many")],
                 f"{a} groups of {b}: {' + '.join([str(b)]*a)} = {a*b}, or {a} × {b} = {a*b}.", "Count in groups.")
    return Q("Y3-N-07", 2, "One-step", f"{a} {g} each have {b} {t}. Which of these shows how to find the total number of {t}?", " + ".join([str(b)]*a),
             [(f"{a} + {b}", "added the number of groups and the group size"), (" + ".join([str(a)]*b) if a != b else f"{b} + {b}", "swapped groups and group size"), (f"{a} × {a}", "multiplied the wrong numbers")],
             f"There are {a} groups with {b} in each, so add {b} {a} times.", order=False)

def y3_n08():
    k = R.randint(2, 5); per = R.randint(2, 9); tot = k*per
    n = nm(); g, t = R.choice(GROUPS)
    return Q("Y3-N-08", 2, "One-step", f"{n} shares {tot} {t} equally between {k} {g}. How many {t} go in each?", per,
             [(k, "gave the number of groups"), (tot-k, "subtracted instead of sharing"), (tot+k, "added instead of sharing")],
             f"{k} groups of {per} make {tot}, so each gets {per}.", "What times %d makes %d?" % (k, tot))

def y3_n09():
    if R.random() < .5:
        n = R.choice(range(6, 31, 2))
        return Q("Y3-N-09", 2, "One-step", f"What is half of {n}?", n//2,
                 [(n-2, "took away 2"), (n*2, "doubled instead of halving"), (n//2+1, "miscounted when sharing")],
                 f"Half means 2 equal groups. {n} shared into 2 is {n//2}.")
    n = R.choice([8, 12, 16, 20, 24, 28, 32, 40])
    who = nm()
    return Q("Y3-N-09", 3, "One-step", f"{who} has {n} grapes. {who} eats one-quarter of them. How many grapes does {who} eat?", n//4,
             [(n//2, "found half instead of a quarter"), (n-4, "took away 4"), (4, "gave the number of parts")],
             f"One-quarter means 4 equal groups. {n} ÷ 4 = {n//4}.")

def y3_n10():
    d = R.choice([3, 4, 5, 6, 8]); k = R.randint(2, d-1); n = nm()
    item = R.choice(["pizza", "cake", "pie", "chocolate bar"])
    return Q("Y3-N-10", 3, "One-step", f"A {item} is cut into {d} equal pieces. {n} eats {k} pieces. What fraction of the {item} does {n} eat?", f"{k}/{d}",
             [(f"{d-k}/{d}", "gave the fraction left over"), (f"{d}/{k}", "wrote the fraction upside down"), (f"1/{k}", "thinks the number eaten goes on the bottom")],
             f"There are {d} equal pieces and {k} were eaten, so {k}/{d}.", order=False)

ITEMS3 = [("juice", 150, 320), ("apple", 50, 120), ("sandwich", 300, 650), ("muffin", 200, 450), ("banana", 40, 90), ("pencil", 60, 180), ("icy pole", 80, 200)]
def y3_n11():
    t = R.randint(0, 1)
    if t == 0:
        (i1, a1, b1), (i2, a2, b2) = R.sample(ITEMS3, 2)
        p1 = R.randrange(a1, b1, 10); p2 = R.randrange(a2, b2, 10)
        if (p1 % 100) + (p2 % 100) < 100: p2 += 50 if p2 % 100 <= 40 else 0
        n = nm()
        tot = p1 + p2
        w = [(dollars(tot-100) if tot >= 200 else money(tot-100), "forgot to carry the extra dollar"),
             (dollars(tot+100), "carried an extra dollar"), (dollars(abs(p1-p2)) if abs(p1-p2) >= 100 else money(abs(p1-p2)), "subtracted instead of adding")]
        return Q("Y3-N-11", 3, "One-step", f"{n} buys a {i1} for {money(p1)} and a {i2} for {money(p2)}. How much does {n} spend altogether?",
                 dollars(tot), w, f"{money(p1)} + {money(p2)} = {dollars(tot)}. Add the cents, carrying 100 cents as $1.")
    note = R.choice([500, 1000]); p = R.randrange(120, note-50, 5)
    n = nm(); item = R.choice(["a book", "a toy car", "a kite", "some fruit", "a drink bottle"])
    ch = note - p
    w = [(dollars(ch+100) if ch+100 >= 100 else money(ch+100), "did not take away the borrowed dollar"),
         (dollars(p) if p >= 100 else money(p), "gave the price, not the change"), (dollars(ch-100) if ch-100 >= 100 else money(ch-100), "took away an extra dollar")]
    w = [x for x in w if "-" not in x[0]]
    return Q("Y3-N-11", 4, "One-step", f"{n} buys {item} for {dollars(p)} and pays with a ${note//100} note. How much change does {n} get?",
             dollars(ch) if ch >= 100 else money(ch), w, f"Change = ${note//100}.00 − {dollars(p)} = {dollars(ch) if ch>=100 else money(ch)}. Counting on from {dollars(p)} also works.", "Count on from the price to the note.")

def y3_n13():
    a, b = R.randint(20, 60), R.randint(5, 19); x, y = nm2()
    thing = R.choice(["stickers", "shells", "cards", "points", "stamps"])
    return Q("Y3-N-13", 3, "One-step", f"{x} has {a} {thing}. That is {b} more than {y}. How many {thing} does {y} have?", a-b,
             [(a+b, "added because of the word 'more'"), (b, "gave the difference"), (a, "gave how many " + x + " has")],
             f"{x} has more, so {y} has fewer: {a} − {b} = {a-b}.", "Who has more?")

def y3_n14():
    t = R.randint(0, 3); n = nm()
    if t == 0:
        p, e, g = R.randint(2, 5), R.choice([4, 5, 6, 8, 10]), R.randint(3, 9)
        return Q("Y3-N-14", 4, "Multi-step", f"{n} has {p} packs of footy cards. Each pack has {e} cards. {n} gives {g} cards to a friend. How many cards does {n} have now?", p*e-g,
                 typed=True, typed_wrong=f"{p*e} (stopped after the first step); {p+e-g} (added instead of multiplying); {p*e+g} (added the {g})",
                 expl=f"All the cards: {p} × {e} = {p*e}. Then {p*e} − {g} = {p*e-g}.")
    if t == 1:
        a, b, k = R.randint(8, 20), R.randint(8, 20), R.choice([2, 3, 4])
        while (a+b) % k: b += 1
        x, y = nm2()
        return Q("Y3-N-14", 4, "Multi-step", f"{x} picked {a} strawberries and {y} picked {b}. They shared all of them equally between {k} people. How many did each person get?", (a+b)//k,
                 typed=True, typed_wrong=f"{a+b} (stopped after adding); {a//k if a%k==0 else ''} (shared only one amount)",
                 expl=f"Total: {a} + {b} = {a+b}. Shared by {k}: {a+b} ÷ {k} = {(a+b)//k}.")
    if t == 2:
        start, sp, gain = R.randint(30, 60), R.randint(10, 25), R.randint(5, 20)
        return Q("Y3-N-14", 4, "Multi-step", f"A bus has {start} people on it. At the first stop {sp} people get off and {gain} people get on. How many people are on the bus now?", start-sp+gain,
                 [(start-sp, "forgot the people who got on"), (start+sp+gain, "added everything"), (start-sp-gain, "took away the people who got on")],
                 f"{start} − {sp} = {start-sp}. Then {start-sp} + {gain} = {start-sp+gain}.")
    s, b = R.randint(3, 9), R.randint(3, 9)
    tot = s + (s+b)
    x, y = nm2()
    return Q("Y3-N-14", 5, "Multi-step", f"{x} and {y} caught {tot} fish altogether. {y} caught {b} more fish than {x}. How many fish did {y} catch?", s+b,
             typed=True, typed_wrong=f"{tot//2} (split the total in half); {tot-b} (took away the difference only); {s} (gave {x}'s amount)",
             expl=f"Take away the extra {b}: {tot} − {b} = {tot-b}. Share equally: {(tot-b)//2} each. {y} has {b} more: {(tot-b)//2} + {b} = {s+b}.")

def y3_n15():
    odd = R.randrange(101, 999, 2); evens = R.sample(range(100, 999, 2), 3)
    evens = [e for e in evens]
    # make distractors whose first digit is odd
    return Q("Y3-N-15", 3, "One-step", "Which of these numbers is odd?", odd,
             [(evens[0], "looked at the first digit, not the last"), (evens[1], "looked at the first digit, not the last"), (evens[2], "guessed")],
             f"A number is odd if its ones digit is 1, 3, 5, 7 or 9. {odd} ends in {odd%10}.")

def y3_a01():
    s = R.choice([2, 3, 4, 5, 10, 25]); a = R.randint(1, 40); down = R.random() < .4
    if down: a += 5*s
    seq = [a + (i*s if not down else -i*s) for i in range(4)]
    nxt = a + (4*s if not down else -4*s)
    w = [(nxt + (1 if not down else -1), "counted by ones instead of by %d" % s), (nxt + (s if not down else -s), "skipped a number in the pattern"), (seq[3]-(s if not down else -s), "went the wrong way")]
    return Q("Y3-A-01", 2, "One-step", f"{'Counting down' if down else 'Counting up'}: {', '.join(map(str, seq))}, ?  What number comes next?", nxt, w,
             f"The pattern {'goes down' if down else 'goes up'} by {s} each time. {seq[3]} {'−' if down else '+'} {s} = {nxt}.", "How much does it change each time?")

def y3_a02():
    a, b = R.randint(6, 9), R.randint(5, 9); s = a+b
    return Q("Y3-A-02", 1, "One-step", f"{a} + {b} = ?", s, [(s-1, "counted on and included the starting number"), (s+1, "counted one too many"), (a-b if a > b else b-a+10, "subtracted")],
             f"Make ten: {a} + {10-a} = 10, then {b-(10-a)} more makes {s}.")

def y3_a03():
    if R.random() < .5:
        l, h = R.randint(5, 15), R.randint(12, 30); n = nm()
        thing = R.choice(["marbles", "cards", "stickers", "beads"])
        return Q("Y3-A-03", 3, "One-step", f"{n} had some {thing}. {n} lost {l} of them. Now {n} has {h}. How many {thing} did {n} have at the start?", h+l,
                 typed=True, typed_wrong=f"{abs(h-l)} (subtracted because of the word 'lost'); {h} (gave the number now)",
                 expl=f"Work backwards: put back the {l} lost. {h} + {l} = {h+l}.")
    a, b = R.randint(5, 30), R.randint(35, 70)
    return Q("Y3-A-03", 2, "One-step", f"□ + {a} = {b}. What number goes in the box?", b-a,
             [(a+b, "added the numbers shown"), (b-a+1, "counted on and included the start"), (b, "copied the answer")],
             f"What adds to {a} to make {b}? {b} − {a} = {b-a}.")

def y3_a04():
    t = R.choice([2, 5, 10]); k = R.randint(3, 10)
    return Q("Y3-A-04", 1, "One-step", f"{k} × {t} = ?", k*t, [(k+t, "added instead of multiplying"), (k*t-t, "counted one group short"), (k*t+t, "counted one group too many")],
             f"Count in {t}s {k} times: {k*t}.")

def y3_a05():
    t = R.choice([3, 4]); k = R.randint(4, 9)
    return Q("Y3-A-05", 2, "One-step", f"There are {k} tables. Each table has {t} chairs. How many chairs are there?", k*t,
             [(k+t, "added instead of multiplying"), (k*t-t, "counted one table short"), (k*(7-t), "used the wrong times table")],
             f"{k} × {t} = {k*t}.")

def y3_m01():
    a, b = R.randint(12, 30), R.randint(5, 11); x, y = R.sample(["pencil", "crayon", "ribbon", "stick", "worm", "leaf"], 2)
    return Q("Y3-M-01", 2, "One-step", f"A {x} is {a} cm long. A {y} is {b} cm long. How much longer is the {x} than the {y}?", a-b,
             [(a+b, "added the lengths"), (a, "gave the length of the " + x), (a-b+1, "counted the starting mark")],
             f"Difference: {a} − {b} = {a-b} cm.", unit="cm")

UNITS = [("the mass of a watermelon", "kilograms", [("litres", "used a unit for how much something holds"), ("centimetres", "used a unit for length"), ("hours", "used a unit for time")]),
         ("the length of a pencil", "centimetres", [("kilograms", "used a unit for mass"), ("litres", "used a unit for capacity"), ("kilometres", "chose a unit far too big")]),
         ("how much water a bucket holds", "litres", [("metres", "used a unit for length"), ("grams", "used a unit for mass"), ("minutes", "used a unit for time")]),
         ("the distance from Sydney to Perth", "kilometres", [("centimetres", "chose a unit far too small"), ("kilograms", "used a unit for mass"), ("litres", "used a unit for capacity")]),
         ("the mass of a feather", "grams", [("kilograms", "chose a unit far too big"), ("metres", "used a unit for length"), ("litres", "used a unit for capacity")]),
         ("the height of a door", "metres", [("kilograms", "used a unit for mass"), ("millilitres", "used a unit for capacity"), ("kilometres", "chose a unit far too big")])]
def y3_m02():
    if R.random() < .5:
        what, ans, w = R.choice(UNITS)
        return Q("Y3-M-02", 2, "One-step", f"Which unit is best for measuring {what}?", ans, w, f"{ans.capitalize()} are the best fit for {what}.", order=False)
    s, e = R.randint(1, 4), R.randint(7, 14)
    obj = R.choice(["crayon", "key", "eraser", "leaf", "toy car"])
    return Q("Y3-M-02", 3, "One-step", f"A {obj} lies along a ruler. One end is at the {s} cm mark and the other end is at the {e} cm mark. How long is the {obj}?", e-s,
             [(e, "read the end mark without starting from 0"), (e-s+1, "counted the marks, not the spaces"), (e+s, "added the two marks")],
             f"Length = end − start = {e} − {s} = {e-s} cm.", unit="cm", diagram="Ruler 0–15 cm with the object from the start mark to the end mark")

DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
def y3_m03():
    if R.random() < .5:
        d = R.randrange(7); k = R.choice([3, 4, 5, 8, 9, 10, 12, 15])
        ans = DAYS[(d+k) % 7]
        return Q("Y3-M-03", 3, "One-step", f"Today is {DAYS[d]}. What day of the week will it be in {k} days?", ans,
                 [(DAYS[(d+k-1) % 7], "counted today as day 1"), (DAYS[(d+k+1) % 7], "counted one day too many"), (DAYS[(d-k) % 7], "counted backwards")],
                 f"Count on {k} days from {DAYS[d]} (7 days later is {DAYS[d]} again): {ans}.", order=False)
    s = R.randint(2, 14); wks = R.choice([1, 2]); mon = R.choice(["March", "May", "August", "October"])
    return Q("Y3-M-03", 3, "One-step", f"{nm()}'s swimming lesson is on {s} {mon}. The next lesson is {wks} week{'s' if wks>1 else ''} later. What is the date of the next lesson?", f"{s+7*wks} {mon}",
             [(f"{s+wks} {mon}", "added weeks as days"), (f"{s+7*wks-1} {mon}", "counted the first day"), (f"{s+7*wks+1} {mon}", "counted one day too many")],
             f"{wks} week{'s' if wks>1 else ''} = {7*wks} days. {s} + {7*wks} = {s+7*wks}.", order=False)

def y3_m04():
    h = R.randint(1, 11); m = R.choice([0, 15, 30, 45])
    pos = {0: 12, 15: 3, 30: 6, 45: 9}[m]
    hourdesc = {0: f"exactly on {h}", 15: f"just past {h}", 30: f"halfway between {h} and {h % 12 + 1}", 45: f"nearly at {h % 12 + 1}"}[m]
    names = {0: f"{h} o'clock", 15: f"quarter past {h}", 30: f"half past {h}", 45: f"quarter to {h % 12 + 1}"}
    ans = names[m]
    w = [({0: f"half past {h}", 15: f"quarter to {h}", 30: f"half past {h%12+1}", 45: f"quarter past {h%12+1}"}[m], "mixed up 'past' and 'to'" if m in (15, 45) else "misread the hour hand"),
         (f"{h}:{pos:02d}" if pos != 12 else f"{h}:12", f"read the number {pos} as minutes"),
         ({0: f"{h%12+1} o'clock", 15: f"quarter past {pos}", 30: f"half past {pos}", 45: f"quarter past {pos}"}[m], "swapped the hour and minute hands")]
    return Q("Y3-M-04", 2, "One-step", f"On a clock, the short hand is {hourdesc}. The long hand points to {pos}. What time is it?", ans, w,
             f"The long hand on {pos} means {'o’clock' if m==0 else str(m)+' minutes past'}. The short hand shows the hour. So it is {ans}.", order=False,
             diagram=f"Analog clock showing {ans}")

def y3_m05():
    if R.random() < .5:
        return Q("Y3-M-05", 3, "One-step", "How many minutes are in one and a half hours?", 90,
                 [(150, "read 1.5 hours as 1 hour 50 minutes"), (130, "added 30 to 100"), (60, "gave one hour only")], "1 hour = 60 minutes, half an hour = 30 minutes. 60 + 30 = 90.")
    h = R.randint(1, 10); m = R.choice([10, 15, 20, 25]); d = R.choice([20, 30, 40])
    e = m + d; eh, em = (h + e//60), e % 60
    return Q("Y3-M-05", 3, "One-step", f"A show starts at {h}:{m:02d}. It lasts {d} minutes. What time does it finish?", f"{eh}:{em:02d}",
             [(f"{h}:{m+d}" if m+d >= 60 else f"{h+1}:{(m+d)%60:02d}", "added minutes past 60 without changing the hour" if m+d >= 60 else "added an extra hour"),
              (f"{h}:{abs(m-d):02d}" if m != d else f"{h}:05", "subtracted"), (f"{h+d//10}:{m:02d}", "added the minutes as hours")],
             f"{h}:{m:02d} + {d} minutes = {eh}:{em:02d}.", order=False)

DIR = ["north", "east", "south", "west"]
def y3_m06():
    d = R.randrange(4); t = R.choice([("a quarter turn clockwise", 1), ("a quarter turn anticlockwise", -1), ("a half turn", 2)])
    ans = DIR[(d + t[1]) % 4]
    w = [(DIR[(d - t[1]) % 4], "turned the wrong way"), (DIR[d], "thinks the turn brings you back"), (DIR[(d + 2) % 4] if t[1] != 2 else DIR[(d+1) % 4], "turned too far" if t[1] != 2 else "made a quarter turn instead")]
    return Q("Y3-M-06", 2, "One-step", f"{nm()} is facing {DIR[d]}. They make {t[0]}. Which way are they facing now?", ans, w,
             f"Clockwise goes north → east → south → west. From {DIR[d]}, {t[0]} gives {ans}.", order=False)

def y3_m07():
    w_, h_ = R.randint(3, 6), R.randint(2, 4)
    if R.random() < .55:
        p = 2*(w_+h_)
        return Q("Y3-M-07", 3, "One-step", f"A rectangle on grid paper is {w_} squares long and {h_} squares wide. Each square side is 1 metre. What is the perimeter (the distance around the outside)?", p,
                 [(w_+h_, "added only two sides"), (w_*h_, "counted the squares inside (area)"), (p-h_, "missed one side")],
                 f"Go around the outside: {w_} + {h_} + {w_} + {h_} = {p} metres.", unit="metres", diagram=f"{w_} by {h_} rectangle on a square grid")
    a = w_*h_
    return Q("Y3-M-07", 3, "One-step", f"A rug covers {w_} rows of {h_} floor tiles. How many tiles does it cover?", a,
             [(w_+h_, "added the sides"), (2*(w_+h_), "counted around the edge (perimeter)"), (a-h_, "missed a row")],
             f"{w_} rows of {h_}: {w_} × {h_} = {a} tiles.", diagram=f"{w_} by {h_} rug on tiles")

SHAPES2 = {"triangle": 3, "square": 4, "rectangle": 4, "pentagon": 5, "hexagon": 6, "octagon": 8}
def y3_s01():
    s = R.choice(list(SHAPES2)); n = SHAPES2[s]
    if R.random() < .5:
        return Q("Y3-S-01", 1, "One-step", f"How many corners does a {s} have?", n, [(n+1, "counted one corner twice"), (n-1, "missed a corner"), (n*2, "counted sides and corners together")],
                 f"A {s} has {n} sides and {n} corners.")
    other = [k for k in SHAPES2 if SHAPES2[k] != n]; R.shuffle(other)
    return Q("Y3-S-01", 1, "One-step", f"Which shape has exactly {n} straight sides?", s, [(o, f"mixed up the {o} with the {s}") for o in other[:3]],
             f"A {s} has {n} straight sides.", order=False)

SOLIDS = {"cube": (6, 12, 8), "rectangular prism": (6, 12, 8), "triangular prism": (5, 9, 6), "square pyramid": (5, 8, 5), "triangular pyramid": (4, 6, 4)}
CTX3D = {"cube": "dice", "rectangular prism": "cereal box", "triangular prism": "camping tent", "square pyramid": "model of an Egyptian pyramid", "triangular pyramid": "tetrahedron puzzle piece"}
def solid_q(skill, diff):
    s = R.choice(list(SOLIDS)); f, e, v = SOLIDS[s]
    kind = R.choice(["faces", "edges", "corners"])
    val = {"faces": f, "edges": e, "corners": v}[kind]
    w = [(x, f"counted {k} instead of {kind}") for k, x in (("faces", f), ("edges", e), ("corners", v)) if k != kind]
    w.append((val-1, "missed one that can't be seen"))
    if val - 1 in (f, e, v) or len({f, e, v}) < 3:
        w.append((val+2, "counted some twice"))
    return Q(skill, diff, "One-step", f"A {CTX3D[s]} is shaped like a {s}. How many {kind} does it have?", val, w,
             f"A {s} has {f} faces, {e} edges and {v} corners.", diagram=f"Picture of a {CTX3D[s]} ({s})")

def y3_s02():
    if R.random() < .25:
        objs = [("tennis ball", "sphere"), ("tin of beans", "cylinder"), ("ice-cream cone", "cone"), ("dice", "cube")]
        o, a = R.choice(objs)
        others = [x for x in ["sphere", "cylinder", "cone", "cube", "pyramid"] if x != a]; R.shuffle(others)
        return Q("Y3-S-02", 1, "One-step", f"A {o} is most like which 3D object?", a, [(x, "mixed up the names of 3D objects") for x in others[:3]], f"A {o} is shaped like a {a}.", order=False)
    return solid_q("Y3-S-02", 2)

COLS = "ABCDE"
def grid_move(skill, diff):
    c, r = R.randint(0, 1), R.randint(1, 3)
    dc, dr = R.randint(1, 2), R.randint(1, 2)
    place, target = R.sample(["the pool", "the library", "the canteen", "the oval", "the office", "the garden"], 2)
    ans = f"{COLS[c+dc]}{r+dr}"
    w = [(f"{COLS[c+dr]}{r+dc}" if dc != dr else f"{COLS[c+dc]}{r}", "swapped across and up" if dc != dr else "forgot to move up"),
         (f"{COLS[c+dc]}{r+dr-1}", "moved one square short"), (f"{COLS[c]}{r+dr}", "forgot to move across"), (f"{COLS[c+dc+1]}{r+dr}", "moved one square too far across")]
    return Q(skill, diff, "Multi-step", f"On a map grid, columns are labelled A to E (left to right) and rows 1 to 5 (bottom to top). {place.capitalize()} is at {COLS[c]}{r}. {target.capitalize()} is {dc} square{'s' if dc>1 else ''} to the right and {dr} square{'s' if dr>1 else ''} up from {place}. Where is {target}?",
             ans, w, f"Move right {dc} from {COLS[c]} to {COLS[c+dc]}, then up {dr} from row {r} to row {r+dr}: {ans}.", order=False, diagram="5 × 5 map grid with labelled columns and rows")

def y3_s03():
    if R.random() < .6: return grid_move("Y3-S-03", 3)
    kids = R.sample(NAMES, 5)
    i = R.randint(1, 3)
    side = R.choice(["left", "right"])
    ans = kids[i-1] if side == "left" else kids[i+1]
    return Q("Y3-S-03", 2, "One-step", f"Five children stand in a line facing you: {', '.join(kids)} (from your left to your right). Who is standing directly to the {side} of {kids[i]}, as you look at them?", ans,
             [(kids[i+1] if side == "left" else kids[i-1], "mixed up left and right"), (kids[i], "chose the named child"), (kids[0] if side == "right" else kids[4], "chose the end of the line")],
             f"Looking from your side, the child to the {side} of {kids[i]} is {ans}.", order=False)

SYM = list("AHIMOTUVWXY"); NONSYM = list("FGJLNPQRSZ")
def y3_s04():
    if R.random() < .6:
        a = R.choice(SYM); w = R.sample(NONSYM, 3)
        return Q("Y3-S-04", 2, "One-step", "Which capital letter has a line of symmetry?", a, [(x, "did not check that both halves match") for x in w],
                 f"A fold line through {a} makes two halves that match exactly.", order=False)
    shp = R.choice([("square", 4), ("rectangle", 2), ("equilateral triangle", 3), ("circle", "more than 4")])
    if shp[0] == "circle":
        return Q("Y3-S-04", 3, "One-step", "Which of these shapes has the most lines of symmetry?", "circle",
                 [("square", "thinks a square has the most"), ("rectangle", "counted diagonals of a rectangle"), ("triangle", "guessed")], "A circle can be folded in half along any line through its centre.", order=False)
    return Q("Y3-S-04", 3, "One-step", f"How many lines of symmetry does a {shp[0]} have?", shp[1],
             [(shp[1]+2 if shp[0] == "rectangle" else shp[1]-2, "counted the diagonals" if shp[0] == "rectangle" else "missed the diagonal lines"), (1, "found only one line"), (shp[1]+1, "counted one twice")],
             f"A {shp[0]} has {shp[1]} lines of symmetry.", diagram=f"A {shp[0]}")

def y3_d01():
    cats = R.sample(["red", "blue", "green", "yellow", "purple", "orange"], 4); vals = [R.randint(3, 12) for _ in cats]
    tbl = "; ".join(f"{c} {v}" for c, v in zip(cats, vals))
    if R.random() < .5:
        t = sum(vals)
        return Q("Y3-D-01", 2, "One-step", f"A class voted for their favourite colour. Results: {tbl}. How many children voted altogether?", t,
                 typed=True, typed_wrong=f"{max(vals)} (gave the biggest number); {t-vals[-1]} (left out one colour)", expl=f"Add all the votes: {' + '.join(map(str, vals))} = {t}.")
    i, j = R.sample(range(4), 2)
    if vals[i] == vals[j]: vals[i] += 2; tbl = "; ".join(f"{c} {v}" for c, v in zip(cats, vals))
    a, b = (i, j) if vals[i] > vals[j] else (j, i)
    return Q("Y3-D-01", 2, "One-step", f"A class voted for their favourite colour. Results: {tbl}. How many more children chose {cats[a]} than {cats[b]}?", vals[a]-vals[b],
             [(vals[a]+vals[b], "added instead of finding the difference"), (vals[a], f"gave the {cats[a]} total"), (vals[a]-vals[b]+1, "counted on and included the start")],
             f"{vals[a]} − {vals[b]} = {vals[a]-vals[b]}.")

def y3_d02():
    k = R.choice([2, 5, 10]); pets = R.sample(["dogs", "cats", "fish", "birds", "rabbits"], 3); n = [R.randint(1, 6) for _ in pets]
    if n[0] == n[1]: n[0] += 1
    a, b = (0, 1) if n[0] > n[1] else (1, 0)
    desc = "; ".join(f"{p}: {c} paw pictures" for p, c in zip(pets, n))
    if R.random() < .5:
        return Q("Y3-D-02", 3, "One-step", f"A picture graph shows pets in a class. Key: each paw picture = {k} pets. {desc}. How many more {pets[a]} than {pets[b]} are there?", (n[a]-n[b])*k,
                 [(n[a]-n[b], "counted pictures and ignored the key"), (n[b]*k, f"gave the number of {pets[b]}"), ((n[a]+n[b])*k, "added instead of finding the difference")],
                 f"{pets[a].capitalize()}: {n[a]} × {k} = {n[a]*k}. {pets[b].capitalize()}: {n[b]} × {k} = {n[b]*k}. Difference: {(n[a]-n[b])*k}.", diagram="Picture graph with key")
    p = R.randrange(3)
    return Q("Y3-D-02", 2, "One-step", f"A picture graph shows pets in a class. Key: each paw picture = {k} pets. {desc}. How many {pets[p]} are there?", n[p]*k,
             [(n[p], "counted pictures and ignored the key"), (n[p]+k, "added the key instead of multiplying"), (n[p]*k-k, "missed one picture")],
             f"{n[p]} pictures × {k} = {n[p]*k}.", diagram="Picture graph with key")

def y3_p01():
    t = R.randint(0, 3)
    r, b = R.randint(6, 12), 1
    opts = ["certain", "likely", "unlikely", "impossible"]
    if t == 0:
        q, a = f"A bag has {r} red marbles and {b} blue marble. You take one without looking. Taking a blue marble is", "unlikely"
    elif t == 1:
        q, a = f"A bag has {r} red marbles and {b} blue marble. You take one without looking. Taking a red marble is", "likely"
    elif t == 2:
        q, a = f"A bag has only {r} red marbles. You take one without looking. Taking a green marble is", "impossible"
    else:
        q, a = f"A bag has only {r} red marbles. You take one without looking. Taking a red marble is", "certain"
    lab = {"certain": "thinks it must happen", "likely": "thinks it will probably happen", "unlikely": "mixed up unlikely and impossible" if a == "impossible" else "thinks it probably won't happen", "impossible": "thinks unlikely means impossible"}
    return Q("Y3-P-01", 2, "One-step", q + "…", a, [(o, lab[o]) for o in opts if o != a], f"Compare how many of each colour there are. The answer is {a}.", order=False)

def y3_p02():
    k = R.randint(3, 5)
    return Q("Y3-P-02", 3, "One-step", f"{nm()} flips a coin and gets heads {k} times in a row. What is true about the next flip?", "Heads and tails are equally likely",
             [("Tails is more likely", "thinks tails is 'due'"), ("Heads is more likely", "thinks the streak will continue"), ("It will definitely be tails", "thinks a streak must end")],
             "A coin has no memory. Each flip has the same chance of heads or tails.", order=False)

Y3 = [(y3_n01, 4), (y3_n02, 5), (y3_n03, 2), (y3_n04, 5), (y3_n05, 5), (y3_n06, 2), (y3_n07, 4), (y3_n08, 4), (y3_n09, 3), (y3_n10, 2), (y3_n11, 6), (y3_n13, 3), (y3_n14, 8), (y3_n15, 1),
      (y3_a01, 5), (y3_a02, 2), (y3_a03, 5), (y3_a04, 2), (y3_a05, 1),
      (y3_m01, 3), (y3_m02, 4), (y3_m03, 5), (y3_m04, 5), (y3_m05, 2), (y3_m06, 3), (y3_m07, 5),
      (y3_s01, 6), (y3_s02, 12), (y3_s03, 9), (y3_s04, 7), (y3_d01, 7), (y3_d02, 8), (y3_p01, 4), (y3_p02, 1)]

# ---------------- YEAR 5 ----------------
def y5_n01():
    n = R.randint(10000, 99999)
    s = str(n); i = R.randint(0, 3)
    dgt = int(s[i])
    if dgt == 0 or s.count(s[i]) > 1: return None
    val = dgt * 10**(4-i)
    w = [(dgt, "gave the digit, not its value"), (val*10, "used the place one to the left"), (val//10 if val >= 10 else val*100, "used the place one to the right")]
    return Q("Y5-N-01", 2, "One-step", f"In the number {n:,}, what is the value of the digit {dgt}?", f"{val:,}", [(f"{v:,}", l) for v, l in w],
             f"The {dgt} is in the {['ten thousands','thousands','hundreds','tens'][i]} place, so it is worth {val:,}.")

def y5_n02():
    a = R.randint(3, 8)
    opts = [f"0.{a}", f"0.{a-1}{R.randint(1,9)}", f"0.0{R.randint(a+1,9)}", f"0.{a-1}{R.randint(1,9)}{R.randint(1,9)}"]
    if len(set(opts)) < 4: return None
    return Q("Y5-N-02", 2, "One-step", f"Which number is the largest?  {', '.join(sorted(opts, key=lambda x: R.random()))}", opts[0],
             [(opts[1], f"thinks {opts[1][2:]} is bigger than {a}, so {opts[1]} is bigger"), (opts[2], "read the digit and ignored the zero after the point"), (opts[3], "thinks the longest decimal is the biggest")],
             f"Compare the tenths first: {opts[0]} has {a} tenths, more than any other.")

def y5_n03():
    a = R.randint(2, 8); nums = [f"0.{a}", f"0.{a}05", f"0.{a}5", f"0.{a}15"]
    order = sorted(nums, key=float)
    return Q("Y5-N-03", 4, "One-step", f"Which list is in order from smallest to largest?", ", ".join(order),
             [(", ".join(sorted(nums, key=len)), "ordered by number of digits"), (", ".join(reversed(order)), "ordered largest to smallest"),
              (", ".join([nums[0], nums[2], nums[3], nums[1]]), "compared the digits after the point as whole numbers")],
             f"Line up the places: {', '.join(x.ljust(5,'0') for x in order)}. So the order is {', '.join(order)}.", order=False)

def y5_n04():
    t = R.choice([("odd", "odd", "even"), ("odd", "even", "odd"), ("even", "even", "even")])
    return Q("Y5-N-04", 3, "One-step", f"When you add an {t[0]} number and an {t[1]} number, the answer is always…", t[2],
             [("odd" if t[2] == "even" else "even", "tested one example and guessed"), ("sometimes odd and sometimes even", "did not test enough examples"), ("a multiple of 10", "confused even with multiples of 10")],
             f"Example: {'3 + 5 = 8' if t==('odd','odd','even') else '3 + 4 = 7' if t[2]=='odd' else '4 + 6 = 10'}. It is always {t[2]}.", order=False)

def y5_n05():
    n, d = R.choice([(1, 2), (1, 3), (2, 3), (3, 4), (2, 5), (3, 5), (1, 4)])
    k = R.randint(2, 4)
    return Q("Y5-N-05", 3, "One-step", f"Which fraction is equal to {n}/{d}?", f"{n*k}/{d*k}",
             [(f"{n}/{d*k}", "multiplied only the bottom number"), (f"{n+k}/{d+k}", f"added {k} to the top and bottom"), (f"{n*k}/{d+k}", "multiplied the top but added to the bottom")],
             f"Multiply top and bottom by {k}: {n}×{k} = {n*k}, {d}×{k} = {d*k}.", order=False)

def y5_n06():
    d = R.choice([3, 4, 5, 6, 8, 10]); m = R.randint(1, d-1); whole = R.choice([0, 0, 1, 2])
    ans = f"{whole} {m}/{d}" if whole else f"{m}/{d}"
    return Q("Y5-N-06", 3, "One-step", f"A number line from {whole} to {whole+1} is split into {d} equal spaces. An arrow points to the {['','1st','2nd','3rd','4th','5th','6th','7th','8th','9th'][m]} mark after {whole}. What number is the arrow pointing to?", ans,
             [((f"{whole} " if whole else "") + f"{m}/{d+1}", "counted the marks instead of the spaces"), ((f"{whole} " if whole else "") + f"1/{m}" if m > 1 else (f"{whole} " if whole else "") + f"{m}/{d-1}", "mixed up the top and bottom numbers" if m > 1 else "counted one space too few"),
              ((f"{whole+1} " ) + f"{m}/{d}", "started from the wrong whole number")],
             f"Each space is 1/{d}. The arrow is {m} spaces past {whole}: {ans}.", order=False, diagram="Number line with equal spaces and an arrow")

def y5_n07():
    f, dec, w = R.choice([("1/4", "0.25", [("0.4", "wrote the bottom number after the point"), ("1.4", "wrote the top and bottom with a point between"), ("0.14", "wrote the digits after the point")]),
                          ("3/10", "0.3", [("3.10", "wrote the top and bottom with a point between"), ("0.03", "used hundredths instead of tenths"), ("0.310", "wrote the digits after the point")]),
                          ("1/2", "0.5", [("0.2", "wrote the bottom number after the point"), ("1.2", "wrote the top and bottom with a point between"), ("0.12", "wrote the digits after the point")]),
                          ("7/100", "0.07", [("0.7", "used tenths instead of hundredths"), ("7.100", "wrote the top and bottom with a point between"), ("0.007", "used thousandths")]),
                          ("3/4", "0.75", [("0.34", "wrote the digits after the point"), ("3.4", "wrote the top and bottom with a point between"), ("0.4", "used only the bottom number")])])
    return Q("Y5-N-07", 3, "One-step", f"Which decimal is equal to {f}?", dec, w, f"{f} = {dec}.")

def y5_n08():
    d = R.choice([5, 6, 7, 8, 9]); a, b = R.randint(1, d-2), 1
    b = R.randint(1, d-1-a)
    return Q("Y5-N-08", 3, "One-step", f"{a}/{d} + {b}/{d} = ?", f"{a+b}/{d}",
             [(f"{a+b}/{2*d}", "added the bottom numbers too"), (f"{a*b}/{d}", "multiplied the top numbers"), (f"{a+b}/{d*d}", "multiplied the bottom numbers")],
             f"Same-sized parts: {a} + {b} = {a+b} parts of {d}. Answer {a+b}/{d}.", order=False)

def y5_n09():
    p = R.choice([10, 25, 50]); amt = R.choice([20, 40, 60, 80, 120, 200]) if p != 10 else R.choice([30, 50, 70, 90, 150])
    if R.random() < .5:
        return Q("Y5-N-09", 3, "One-step", f"What is {p}% of ${amt}?", f"${amt*p//100}",
                 [(f"${amt//p}" if amt % p == 0 else f"${amt-p}", f"divided by {p}" if amt % p == 0 else f"took away {p}"), (f"${amt-amt*p//100}", "found the amount left, not the percentage"), (f"${p}", "gave the percentage as dollars")],
                 f"{p}% = {p}/100. {p}% of ${amt} = ${amt*p//100}.")
    price = R.choice([40, 60, 80, 120, 30, 50])
    off = price*p//100
    return Q("Y5-N-09", 4, "Multi-step", f"A jacket costs ${price}. It is on sale for {p}% off. What is the sale price?", f"${price-off}",
             [(f"${off}", "gave the discount, not the sale price"), (f"${price-p}", f"took ${p} off instead of {p}%"), (f"${price+off}", "added the discount")],
             f"{p}% of ${price} = ${off}. ${price} − ${off} = ${price-off}.")

def y5_n10():
    x = R.choice([3.6, 4.25, 0.8, 12.5, 7.04, 2.5]); k = R.choice([10, 100])
    if R.random() < .6:
        ans = round(x*k, 2); ans = int(ans) if ans == int(ans) else ans
        bad = f"{x}0" if k == 10 else f"{x}00"
        return Q("Y5-N-10", 2, "One-step", f"{x} × {k} = ?", ans, [(bad, "added zeros on the end of a decimal"), (round(x*k*10, 2) if k == 10 else round(x*10, 2), "moved the digits the wrong number of places"), (round(x/k, 4), "divided instead of multiplying")],
                 f"Multiplying by {k} moves every digit {1 if k==10 else 2} place{'s' if k==100 else ''} to the left: {ans}.")
    n = R.choice([450, 3600, 72, 900, 1250])
    ans = n/k; ans = int(ans) if ans == int(ans) else ans
    return Q("Y5-N-10", 2, "One-step", f"{n} ÷ {k} = ?", ans, [(n*k, "multiplied instead of dividing"), (n/(k*10) if n/(k*10) != int(n/(k*10)) else int(n/(k*10)), "moved one place too many"), (n-k, "subtracted")],
             f"Dividing by {k} moves every digit {1 if k==10 else 2} place{'s' if k==100 else ''} to the right: {ans}.")

def y5_n11():
    a = R.choice([300, 400, 500, 600, 700, 800, 1000]); b = R.randint(120, a-60)
    if b % 10 == 0: b += 7
    return Q("Y5-N-11", 3, "One-step", f"{a} − {b} = ?", a-b, [(naive_sub(a, b), "took the smaller digit from the larger"), (a-b+100, "forgot to take away the borrowed hundred"), (a-b-10, "took away an extra ten")],
             f"Regroup across the zeros: {a} − {b} = {a-b}. Check: {a-b} + {b} = {a}.")

def y5_n12():
    a, b = R.randint(23, 89), R.randint(3, 9)
    if (a % 10)*b < 10: return None
    ans = a*b; nocarry = (a//10)*b*10 + ((a % 10)*b) % 10
    concat = int(f"{(a//10)*b}{(a%10)*b}")
    return Q("Y5-N-12", 3, "One-step", f"{a} × {b} = ?", ans, [(nocarry, "forgot to add the carried digit"), (concat, "wrote the two part answers side by side"), (a+b, "added")],
             f"{a//10*10} × {b} = {a//10*10*b}, {a%10} × {b} = {(a%10)*b}. {a//10*10*b} + {(a%10)*b} = {ans}.")

def y5_n13():
    a, b = R.randint(14, 48), R.randint(12, 29)
    ans = a*b
    return Q("Y5-N-13", 4, "One-step", f"{a} × {b} = ?", ans, [(a*(b % 10) + a*(b//10), "left out the placeholder zero"), (a*(b % 10), "multiplied by the ones only"), (ans+a*10, "added an extra ten lots")],
             f"{a} × {b%10} = {a*(b%10)}, {a} × {b//10*10} = {a*(b//10*10)}. Total {ans}.")

def y5_n14():
    cap = R.choice([8, 12, 24, 40, 45]); n = cap*R.randint(2, 6) + R.randint(1, cap-1)
    if R.random() < .6:
        what = {8: ("children", "cars that seat"), 12: ("eggs", "cartons that hold"), 24: ("students", "minibuses that seat"), 40: ("people", "buses that seat"), 45: ("students", "buses that seat")}[cap]
        return Q("Y5-N-14", 4, "One-step", f"{n} {what[0]} need to travel. They use {what[1]} {cap} each. What is the fewest number needed so everyone fits?", -(-n//cap),
                 [(n//cap, "ignored the remainder"), (n % cap, "gave the remainder"), (round(n/cap, 1) if n/cap*10 == int(n/cap*10) else n//cap+2, "gave a decimal answer" if n/cap*10 == int(n/cap*10) else "added an extra one")],
                 f"{n} ÷ {cap} = {n//cap} remainder {n%cap}. The leftover {n%cap} still need a place, so {n//cap+1}.")
    k = R.choice([6, 7, 8, 9]); n = k*R.randint(3, 9) + R.randint(1, k-1); who = nm()
    return Q("Y5-N-14", 3, "One-step", f"{who} shares {n} stickers equally among {k} friends, giving each friend as many as possible. {who} keeps the leftovers. How many stickers does {who} keep?", n % k,
             typed=True, typed_wrong=f"{n//k} (gave the amount each friend gets); {k} (gave the number of friends)", expl=f"{n} ÷ {k} = {n//k} remainder {n%k}. The remainder is kept.")

def y5_n15():
    n = R.randint(1, 98)*10 + 5 if R.random() < .5 else R.randint(101, 9899)
    if R.random() < .5:
        base = 10; r = int(math.floor(n/10+0.5))*10
    else:
        base = 100; r = int(math.floor(n/100+0.5))*100
    w = [(r-base, "rounded down when it should round up" if r > n else "went one %d too low" % base), (r+base, "rounded up when it should round down" if r <= n else "went one %d too high" % base), (n, "did not round"), (r*10, "added an extra zero")]
    return Q("Y5-N-15", 2, "One-step", f"Round {n} to the nearest {base}.", r, w, f"Look at the {'ones' if base==10 else 'tens'} digit: {str(n)[-1] if base==10 else str(n)[-2]}. 5 or more rounds up. Answer {r}.")

def y5_n16():
    n = R.choice([24, 36, 18, 30, 42, 48]); f = R.choice([d for d in range(3, 10) if n % d == 0])
    bad = [x for x in range(5, 15) if n % x != 0]
    m = n*2
    return Q("Y5-N-16", 3, "One-step", f"Which of these is a factor of {n}?", f,
             [(m, "gave a multiple instead of a factor"), (bad[0], "guessed a nearby number"), (bad[2], "thinks every number in the times tables is a factor")],
             f"{n} ÷ {f} = {n//f} with no remainder, so {f} is a factor.")

ITEMS5 = [("notebook", 235, 480), ("pen", 120, 290), ("drink", 250, 420), ("sandwich", 550, 890), ("ticket", 1250, 1990)]
def y5_n17():
    i, lo, hi = R.choice(ITEMS5); p = R.randrange(lo, hi, 5); k = R.randint(3, 6)
    tot = p*k
    note = 2000 if tot < 2000 else 5000 if tot < 5000 else 10000
    if R.random() < .5:
        return Q("Y5-N-17", 3, "One-step", f"One {i} costs {dollars(p)}. How much do {k} {i}s cost?", dollars(tot),
                 [(dollars(p+k*100) if True else "", "added instead of multiplying"), (dollars(tot-100), "forgot a carried dollar"), (dollars(tot+100), "carried an extra dollar")],
                 f"{dollars(p)} × {k} = {dollars(tot)}.")
    ch = note - tot
    return Q("Y5-N-17", 4, "Multi-step", f"{nm()} buys {k} {i}s at {dollars(p)} each and pays with a ${note//100} note. How much change is given?", dollars(ch),
             [(dollars(tot), "gave the total cost, not the change"), (dollars(note-p), "took away the price of only one"), (dollars(ch+100) if ch+100 < note else dollars(ch-100) if ch > 100 else dollars(ch+50), "made a regrouping error")],
             f"Cost: {k} × {dollars(p)} = {dollars(tot)}. Change: ${note//100}.00 − {dollars(tot)} = {dollars(ch)}.")

def y5_n18():
    t = R.randint(0, 2)
    if t == 0:
        cost = R.randint(60, 150); have = R.randint(10, 40); per = R.choice([4, 5, 6, 8])
        need = cost - have
        need += (-need) % per; cost = have + need
        return Q("Y5-N-18", 4, "Multi-step", f"{nm()} wants a skateboard that costs ${cost}. They have already saved ${have}. They save ${per} every week. How many more weeks until they have enough?", need//per,
                 typed=True, typed_wrong=f"{need} (stopped after the first step); {math.ceil(cost/per)} (forgot the money already saved); {(cost+have)//per} (added instead of subtracting)",
                 expl=f"Still needed: ${cost} − ${have} = ${need}. ${need} ÷ ${per} = {need//per} weeks.")
    if t == 1:
        a, c, na, nc = R.randint(12, 25), R.randint(6, 12), R.randint(1, 3), R.randint(2, 5)
        return Q("Y5-N-18", 4, "Multi-step", f"Pool entry costs ${a} for adults and ${c} for children. How much does it cost for {na} adult{'s' if na>1 else ''} and {nc} children?", f"${a*na+c*nc}",
                 [(f"${a+c}", "added one adult and one child only"), (f"${(a+c)*(na+nc)}", "multiplied both prices by everyone"), (f"${a*na+c}", "forgot to multiply the child price")],
                 f"Adults: {na} × ${a} = ${a*na}. Children: {nc} × ${c} = ${c*nc}. Total ${a*na+c*nc}.")
    x = R.randint(5, 20); d = R.randint(3, 12); tot = 2*x + d
    p, q = nm2()
    return Q("Y5-N-18", 5, "Multi-step", f"{p} and {q} have {tot} cards altogether. {q} has {d} more cards than {p}. How many cards does {q} have?", x+d,
             typed=True, typed_wrong=f"{tot//2} (halved the total); {tot-d} (took away the difference only); {x} (gave {p}'s amount)",
             expl=f"Remove the extra {d}: {tot} − {d} = {tot-d}. Half each: {x}. {q} has {x} + {d} = {x+d}.")

def y5_n19():
    if R.random() < .5:
        s, d = R.choice([2, 5, 10, 20]), R.randint(3, 9)
        return Q("Y5-N-19", 4, "One-step", f"On a map, 1 centimetre stands for {s} kilometres. Two towns are {d} centimetres apart on the map. How far apart are they really?", s*d,
                 [(s+d, "added the numbers"), (abs(s-d) if s != d else s*d+s, "subtracted the numbers"), (int(f"{d}{s}"), "wrote the numbers side by side")],
                 f"Each centimetre is {s} km, so {d} × {s} = {s*d} km.", unit="km")
    e, p, k = R.choice([(2, 8), (3, 12), (2, 6), (4, 10)]) + (R.choice([2, 3]),)
    return Q("Y5-N-19", 4, "One-step", f"A recipe uses {e} eggs to make {p} pancakes. How many eggs are needed to make {p*k} pancakes?", e*k,
             [(e+p*k-p, "added the difference instead of multiplying"), (e+k, "added instead of multiplying"), (e*k+1, "multiplied then added one")],
             f"{p*k} pancakes is {k} times as many as {p}, so {k} × {e} = {e*k} eggs.")

def y5_a01():
    a, b = R.randint(6, 9), R.randint(6, 9)
    return Q("Y5-A-01", 1, "One-step", f"{a} × {b} = ?", a*b, [(a*b-a, "counted one group short"), (a*b+b, "counted one group too many"), (a+b, "added")], f"{a} × {b} = {a*b}.")

def y5_a02():
    a, b = R.randint(120, 480), R.randint(500, 950)
    if R.random() < .5:
        return Q("Y5-A-02", 2, "One-step", f"□ + {a} = {b}. What is the missing number?", b-a, [(a+b, "added the numbers"), (b-a+10, "made a regrouping error"), (b-a-100, "took away an extra hundred")],
                 f"{b} − {a} = {b-a}.")
    return Q("Y5-A-02", 3, "One-step", f"□ − {a} = {b}. What is the missing number?", a+b, [(b-a, "subtracted instead of adding back"), (a+b-10, "forgot to carry"), (b, "copied the answer")],
             f"Work backwards: {b} + {a} = {a+b}.")

def y5_a03():
    a, b = R.randint(3, 9), R.randint(4, 12)
    if R.random() < .5:
        return Q("Y5-A-03", 3, "One-step", f"□ × {a} = {a*b}. What is the missing number?", b, [(a*b*a, "multiplied instead of dividing"), (a*b-a, "subtracted"), (b+1, "made a times-table slip")],
                 f"{a*b} ÷ {a} = {b}.")
    return Q("Y5-A-03", 3, "One-step", f"{a*b} ÷ □ = {a}. What is the missing number?", b, [(a*b*a, "multiplied"), (a*b-a, "subtracted"), (a, "copied the answer")], f"{a*b} ÷ {b} = {a}.")

def y5_a04():
    if R.random() < .7:
        s, st = R.randint(1, 9), R.choice([3, 4, 5, 6, 7]); n = R.choice([8, 10, 12, 15])
        seq = [s + i*st for i in range(4)]
        ans = s + (n-1)*st
        return Q("Y5-A-04", 4, "Multi-step", f"A pattern goes {', '.join(map(str, seq))}, … What is the {n}th number in the pattern?", ans,
                 [(seq[3]+st, "gave the next number, not the %dth" % n), (n*st, f"multiplied {n} × {st} and ignored the start"), (s + n*st, f"added {st} {n} times instead of {n-1}")],
                 f"It adds {st} each time. From the 1st to the {n}th there are {n-1} jumps: {s} + {n-1} × {st} = {ans}.")
    a, st = R.choice([1.95, 2.4, 3.05, 5.5]), R.choice([0.15, 0.25, 0.05])
    third = round(a - 2*st, 2)
    return Q("Y5-A-04", 4, "Multi-step", f"The first number in a pattern is {a}. Each number is {st} less than the one before. What is the third number?", f"{third:.2f}",
             [(f"{round(a-st,2):.2f}", "gave the second number"), (f"{round(a-3*st,2):.2f}", "took away one step too many"), (f"{round(a+2*st,2):.2f}", "added instead of subtracting")],
             f"{a} − {st} = {round(a-st,2):.2f}, then − {st} = {third:.2f}.")

def y5_m01():
    top = R.choice([100, 200, 500, 1000, 50]); gaps = R.choice([4, 5, 10]); m = R.randint(1, gaps-1)
    val = top*m//gaps
    unit = R.choice(["g", "mL"])
    return Q("Y5-M-01", 3, "One-step", f"A scale goes from 0 to {top} {unit}, with {gaps} equal spaces and only 0 and {top} labelled. The pointer is on the {m}{'st' if m==1 else 'nd' if m==2 else 'rd' if m==3 else 'th'} mark after 0. What does it read?", f"{val} {unit}",
             [(f"{m} {unit}", "counted the marks as 1 each"), (f"{m*10} {unit}" if m*10 != val else f"{m*5} {unit}", "assumed each mark is worth 10" if m*10 != val else "assumed each mark is worth 5"), (f"{top - val} {unit}", "counted from the wrong end")],
             f"Each space is {top} ÷ {gaps} = {top//gaps} {unit}. {m} spaces = {val} {unit}.", diagram="Scale with unlabelled marks")

def y5_m02():
    t = R.choice([("m", "cm", 100), ("kg", "g", 1000), ("L", "mL", 1000), ("km", "m", 1000)])
    x = R.choice([1.5, 2.5, 3.2, 0.75, 4.05, 1.25])
    ans = round(x*t[2]); ans = int(ans)
    return Q("Y5-M-02", 3, "One-step", f"{x} {t[0]} = how many {t[1]}?", ans,
             [(round(x*t[2]/10) if t[2] == 1000 else round(x*1000), "used the wrong conversion number"), (int(str(x).replace(".", "")), "removed the decimal point"), (round(x*t[2]*10), "multiplied by 10 too many")],
             f"1 {t[0]} = {t[2]} {t[1]}. {x} × {t[2]} = {ans} {t[1]}.", unit=t[1])

def y5_m03():
    l, w = R.randint(5, 15), R.randint(2, 9)
    if l == w: l += 1
    if R.random() < .6:
        return Q("Y5-M-03", 2, "One-step", f"A rectangle is {l} cm long and {w} cm wide. What is its perimeter?", 2*(l+w),
                 [(l+w, "added only two sides"), (l*w, "found the area"), (2*l+w, "missed one side")], f"{l} + {w} + {l} + {w} = {2*(l+w)} cm.", unit="cm")
    s = R.randint(3, 12); n = R.choice([3, 5, 6, 8])
    nm_ = {3: "equilateral triangle", 5: "regular pentagon", 6: "regular hexagon", 8: "regular octagon"}[n]
    return Q("Y5-M-03", 3, "One-step", f"A {nm_} has sides of {s} cm. What is its perimeter?", n*s, [(s*4, "assumed it has 4 sides"), (n+s, "added instead of multiplying"), (s*(n-1), "missed one side")],
             f"{n} equal sides: {n} × {s} = {n*s} cm.", unit="cm")

def y5_m04():
    l, w = R.randint(4, 12), R.randint(3, 9)
    if l == w: l += 1
    return Q("Y5-M-04", 2, "One-step", f"A garden bed is {l} m long and {w} m wide. What is its area?", l*w, [(2*(l+w), "found the perimeter"), (l+w, "added the length and width"), (l*w-w, "missed a row")],
             f"Area = length × width = {l} × {w} = {l*w} m².", unit="m²")

def y5_m05():
    a, b, c, d = R.randint(5, 9), R.randint(3, 6), R.randint(2, 4), R.randint(2, 3)
    ar = a*b + c*d
    return Q("Y5-M-05", 5, "Multi-step", f"An L-shaped garden is made from two rectangles joined along a side: one is {a} m by {b} m, the other is {c} m by {d} m. What is the total area in square metres?", ar,
             typed=True, typed_wrong=f"{a+b+c+d} (added the side lengths); {a*b} (found only the bigger rectangle); {a*b*c*d} (multiplied all four numbers)",
             expl=f"{a} × {b} = {a*b}; {c} × {d} = {c*d}; total {ar} m².", diagram="L-shape made of two labelled rectangles")

def t12(h, m):
    suf = "am" if h < 12 else "pm"; hh = h % 12 or 12
    return f"{hh}:{m:02d} {suf}"
def y5_m06():
    sh = R.randint(8, 19); sm = R.choice([5, 10, 15, 20, 30, 35, 40, 45, 50]); dh = R.randint(1, 2); dm = R.choice([15, 20, 25, 35, 40, 45, 50])
    if (sm + dm) < 60: return None
    s = sh*60+sm; e = s + dh*60 + dm
    ans = t12(e//60, e % 60)
    w = [(t12((e-60)//60, e % 60), "forgot the extra hour from the minutes"), (t12((e+60)//60, e % 60), "added an extra hour"), (t12(e//60, (e % 60 + 10) % 60) if (e % 60) < 50 else t12(e//60, (e%60)-10), "miscounted the minutes")]
    evt = R.choice(["A movie", "A soccer tournament", "A school concert", "A bushwalk"])
    return Q("Y5-M-06", 4, "One-step", f"{evt} starts at {t12(sh, sm)} and lasts {dh} hour{'s' if dh>1 else ''} and {dm} minutes. What time does it finish?", ans, w,
             f"{t12(sh, sm)} + {dh} h = {t12(sh+dh, sm)}. Then + {dm} minutes = {ans}.", order=False)

def y5_m07():
    h = R.randint(13, 23); m = R.choice([0, 15, 20, 40, 45])
    ans = t12(h, m)
    return Q("Y5-M-07", 3, "One-step", f"A train leaves at {h}:{m:02d} (24-hour time). What is this in 12-hour time?", ans,
             [(f"{h-10}:{m:02d} pm", "took away 10 instead of 12"), (t12(h-12, m), "used am instead of pm"), (f"{h}:{m:02d} pm", "added pm without converting")],
             f"Subtract 12 from hours after 12: {h} − 12 = {h-12}. So {ans}.", order=False)

def y5_m08():
    a = R.choice([35, 60, 89, 90, 120, 150, 175, 180])
    ans = "acute" if a < 90 else "right" if a == 90 else "obtuse" if a < 180 else "straight"
    others = [x for x in ["acute", "right", "obtuse", "straight"] if x != ans]
    lab = {"acute": "thinks acute means large", "right": "thinks any angle near 90° is right", "obtuse": "mixed up obtuse and acute", "straight": "confused straight with obtuse"}
    return Q("Y5-M-08", 2, "One-step", f"An angle measures {a}°. What type of angle is it?", ans, [(o, lab[o]) for o in others], f"Acute < 90°, right = 90°, obtuse between 90° and 180°, straight = 180°. {a}° is {ans}.", order=False)

def y5_m09():
    a = R.randint(25, 80)
    return Q("Y5-M-09", 4, "One-step", f"Two angles sit side by side on a straight line. One angle is {a}°. What is the other angle?", 180-a,
             [(90-a, "used 90° instead of 180°"), (360-a, "used 360° instead of 180°"), (a, "thinks the angles are equal")], f"Angles on a straight line add to 180°. 180 − {a} = {180-a}°.", unit="°")

SOL5 = dict(SOLIDS, **{"pentagonal prism": (7, 15, 10), "hexagonal prism": (8, 18, 12), "square pyramid": (5, 8, 5), "hexagonal pyramid": (7, 12, 7)})
def y5_s01():
    if R.random() < .3:
        n = R.randint(2, 4); m = R.randint(2, 4); k = R.randint(2, 3)
        tot = n*m*k
        return Q("Y5-S-01", 3, "One-step", f"A solid rectangular stack of cubes is {n} cubes long, {m} cubes wide and {k} cubes high. How many cubes are in the stack?", tot,
                 [(n*m, "counted only the bottom layer"), (n+m+k, "added the dimensions"), (tot - (n-2 if n>2 else 1)*(m-2 if m>2 else 1)*(k-2 if k>2 else 1) if tot > 12 else tot-1, "counted only the cubes you can see")],
                 f"Each layer has {n} × {m} = {n*m} cubes. {k} layers: {tot}.", diagram="Stack of cubes")
    s = R.choice(list(SOL5)); f, e, v = SOL5[s]
    kind = R.choice(["faces", "edges", "vertices (corners)"])
    val = {"faces": f, "edges": e, "vertices (corners)": v}[kind]
    w = [(x, f"counted {k} instead") for k, x in (("faces", f), ("edges", e), ("vertices", v)) if not kind.startswith(k)] + [(val-1, "missed a hidden one"), (val+1, "counted one twice")]
    return Q("Y5-S-01", 3, "One-step", f"How many {kind} does a {s} have?", val, w, f"A {s} has {f} faces, {e} edges and {v} vertices.", diagram=f"Picture of a {s}")

NETS = [("2 triangles and 3 rectangles", "triangular prism"), ("1 square and 4 triangles", "square pyramid"), ("6 squares", "cube"), ("4 triangles", "triangular pyramid"), ("2 circles and 1 rectangle", "cylinder"), ("2 hexagons and 6 rectangles", "hexagonal prism")]
def y5_s02():
    d, a = R.choice(NETS)
    others = [x for x in ["triangular prism", "square pyramid", "cube", "triangular pyramid", "cylinder", "hexagonal prism", "cone"] if x != a]; R.shuffle(others)
    return Q("Y5-S-02", 3, "One-step", f"A net is made of {d}. Which 3D object does it fold into?", a, [(o, "matched only some of the faces") for o in others[:3]],
             f"Count the faces of each object: a {a} has exactly {d}.", order=False, diagram=f"Net of a {a}")

DIR8 = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]
def y5_s03():
    if R.random() < .4: return grid_move("Y5-S-03", 3)
    d = R.randrange(0, 8, 2) if R.random() < .6 else R.randrange(8)
    t1 = R.choice([("a half turn", 4), ("a quarter turn clockwise", 2), ("a quarter turn anticlockwise", -2)])
    t2 = R.choice([("a quarter turn clockwise", 2), ("a quarter turn anticlockwise", -2), ("an eighth of a turn clockwise", 1)])
    ans = DIR8[(d + t1[1] + t2[1]) % 8]
    w = [(DIR8[(d + t1[1]) % 8], "forgot the second turn"), (DIR8[(d + t1[1] - t2[1]) % 8], "turned the wrong way on the second turn"), (DIR8[(d - t1[1] + t2[1]) % 8], "turned the wrong way on the first turn"), (DIR8[(d + 4) % 8], "thinks every turn is a half turn")]
    return Q("Y5-S-03", 3, "Multi-step", f"{nm()} faces {DIR8[d]}. They make {t1[0]}, then {t2[0]}. Which direction are they facing now?", ans, w,
             f"After {t1[0]}: {DIR8[(d+t1[1])%8]}. After {t2[0]}: {ans}.", order=False)

def y5_s04():
    shp = R.choice([("square", 4), ("rectangle", 2), ("equilateral triangle", 3), ("regular hexagon", 6), ("regular pentagon", 5), ("rhombus (not a square)", 2), ("isosceles triangle", 1)])
    n = shp[1]
    return Q("Y5-S-04", 3, "One-step", f"How many lines of symmetry does a {shp[0]} have?", n,
             [(n+2, "counted diagonals that are not mirror lines") if shp[0].startswith("rect") or shp[0].startswith("rhom") else (n*2, "counted each line twice"), (n-1 if n > 1 else 0, "missed a line"), (n+1, "counted one too many"), (4, "assumed four lines")],
             f"A {shp[0]} has {n} line{'s' if n!=1 else ''} of symmetry.", diagram=f"A {shp[0]}")

def y5_s05():
    l, t = R.choice([("b", "flipped over a vertical mirror line (left to right)"), ("b", "flipped over a horizontal mirror line (top to bottom)"), ("b", "turned a half turn"), ("p", "flipped over a vertical mirror line (left to right)"), ("d", "turned a half turn"), ("q", "flipped over a horizontal mirror line (top to bottom)")])
    flipv = {"b": "d", "d": "b", "p": "q", "q": "p"}; fliph = {"b": "p", "p": "b", "d": "q", "q": "d"}; half = {"b": "q", "q": "b", "d": "p", "p": "d"}
    ans = flipv[l] if "vertical" in t else fliph[l] if "horizontal" in t else half[l]
    lab = {flipv[l]: "flipped left to right instead", fliph[l]: "flipped top to bottom instead", half[l]: "turned it instead of flipping", l: "thinks it stays the same (a slide)"}
    return Q("Y5-S-05", 3, "One-step", f"The lowercase letter {l} is {t}. Which letter does it look like now?", ans, [(k, v) for k, v in lab.items() if k != ans], f"After being {t}, {l} looks like {ans}.", order=False)

def y5_d01():
    if R.random() < .5:
        k = R.choice([2, 4, 5, 10, 20]); g = R.randint(3, 9)
        team = R.choice(["Tigers", "Hawks", "Sharks", "Possums"])
        return Q("Y5-D-01", 3, "One-step", f"On a column graph of cricket runs, each gridline is worth {k} runs. The {team}' column reaches the {g}th gridline. How many runs did the {team} score?", g*k,
                 [(g, "counted gridlines and ignored the scale"), (g+k, "added instead of multiplying"), (g*k-k, "miscounted one gridline")],
                 f"{g} gridlines × {k} = {g*k} runs.", diagram="Column graph with scale")
    towns = R.sample(["Ashby", "Bremer", "Cole", "Dunmore", "Elton"], 4); v = [R.randint(12, 48) for _ in range(6)]
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    i = R.randrange(6); a, b = pairs[i]
    tbl = "; ".join(f"{towns[x]}–{towns[y]} {v[j]} km" for j, (x, y) in enumerate(pairs))
    j = R.choice([k for k in range(6) if k != i])
    return Q("Y5-D-01", 3, "One-step", f"A distance table shows: {tbl}. How far is it from {towns[b]} to {towns[a]}?", v[i],
             [(v[j], "read the wrong row"), (v[i]+v[j], "added two distances"), (sum(v[:3]), "added a whole row")],
             f"The distance between two towns is the same both ways: {v[i]} km.", unit="km", diagram="Distance table")

def y5_d02():
    q, a = R.choice([("how the temperature changed during one day", "line graph"), ("how many students chose each sport", "column graph"), ("what fraction of the class walks, rides or drives to school", "pie chart")])
    others = [x for x in ["line graph", "column graph", "pie chart", "list of names"] if x != a]
    return Q("Y5-D-02", 3, "One-step", f"Which display is best for showing {q}?", a, [(o, "did not match the display to the kind of data") for o in others], f"A {a} suits this kind of data best.", order=False)

def y5_d03():
    v = [R.randint(10, 30) for _ in range(5)]; hrs = ["9 am", "10 am", "11 am", "12 pm", "1 pm"]
    if len(set(v)) < 5: return None
    jumps = [v[i+1]-v[i] for i in range(4)]; i = max(range(4), key=lambda k: jumps[k])
    if jumps[i] <= 0: return None
    desc = "; ".join(f"{h}: {x}°C" for h, x in zip(hrs, v))
    ans = f"{hrs[i]} to {hrs[i+1]}"
    hi = max(range(5), key=lambda k: v[k])
    w = [(f"{hrs[j]} to {hrs[j+1]}", "picked a smaller rise" if jumps[j] > 0 else "picked a fall") for j in range(4) if j != i]
    return Q("Y5-D-03", 4, "One-step", f"A line graph shows the temperature: {desc}. Between which two times did the temperature rise the most?", ans, w,
             f"The rises are {', '.join(str(j) for j in jumps)}. The biggest rise is {jumps[i]}°C, from {ans}.", order=False, diagram="Line graph of temperature over time")

def y5_p01():
    if R.random() < .6:
        r, g, y = R.randint(1, 3), 1, R.randint(2, 3)
        if r == y: y += 1
        bl = 12 - r - g - y
        cols = {"red": r, "blue": bl, "green": g, "yellow": y}
        most = max(cols, key=cols.get)
        desc = ", ".join(f"{v} {k}" for k, v in cols.items())
        return Q("Y5-P-01", 2, "One-step", f"A spinner has 12 equal sections: {desc}. Which colour is it most likely to land on?", most,
                 [("yellow", "picked a colour with fewer sections"), ("green", "picked the colour with the fewest sections"), ("all colours are equally likely", "thinks every colour has the same chance")],
                 f"{most.capitalize()} has the most sections ({cols[most]} of 12), so it is most likely.", order=False, diagram="Spinner with 12 coloured sections")
    return Q("Y5-P-01", 3, "One-step", "A normal dice is rolled. Which is most likely?", "rolling an even number",
             [("rolling a 6", "thinks 6 is special"), ("rolling a number greater than 5", "did not count the outcomes"), ("rolling a 1 or a 2", "did not count the outcomes")],
             "Even numbers: 2, 4, 6 = 3 outcomes out of 6. Greater than 5: only 6. A 1 or 2: 2 outcomes.", order=False)

Y5 = [(y5_n01, 2), (y5_n02, 3), (y5_n03, 2), (y5_n04, 2), (y5_n05, 3), (y5_n06, 3), (y5_n07, 3), (y5_n08, 2), (y5_n09, 3), (y5_n10, 3), (y5_n11, 3), (y5_n12, 3), (y5_n13, 1),
      (y5_n14, 3), (y5_n15, 2), (y5_n16, 1), (y5_n17, 5), (y5_n18, 7), (y5_n19, 4),
      (y5_a01, 3), (y5_a02, 4), (y5_a03, 2), (y5_a04, 5),
      (y5_m01, 4), (y5_m02, 3), (y5_m03, 4), (y5_m04, 3), (y5_m05, 2), (y5_m06, 6), (y5_m07, 2), (y5_m08, 2), (y5_m09, 1),
      (y5_s01, 11), (y5_s02, 5), (y5_s03, 8), (y5_s04, 5), (y5_s05, 6), (y5_d01, 11), (y5_d02, 2), (y5_d03, 2), (y5_p01, 4)]
