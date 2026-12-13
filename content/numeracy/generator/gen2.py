import sys, random, math
sys.path.insert(0, '/tmp/scripts')
import gen
from gen import Q, nm, nm2, dollars, money, NAMES, DAYS, DIR8, COLS
R = random.Random(2028)
gen.R = R  # reuse old templates with a new seed

# ---------------- new harder Year 3 templates ----------------
def h3_backwards_money():
    a, b, c = R.randrange(150, 400, 5), R.randrange(100, 300, 5), R.randrange(50, 300, 5)
    n = nm()
    return Q("Y3-N-11", 5, "Multi-step", f"{n} bought a book for {dollars(a)} and a pen for {dollars(b)}. {n} has {dollars(c)} left. How much money did {n} have at the start?", dollars(a+b+c),
             typed=True, typed_wrong=f"{dollars(a+b)} (left out the money remaining); {dollars(abs(c-a-b))} (subtracted)", expl=f"Put it all back together: {dollars(a)} + {dollars(b)} + {dollars(c)} = {dollars(a+b+c)}.")

def h3_teams():
    k = R.choice([3, 4, 5, 6]); n = k*R.randint(3, 6) + R.randint(1, k-1)
    return Q("Y3-N-14", 4, "Multi-step", f"{n} children make teams of {k}. Only full teams can play. How many children will not be in a team?", n % k,
             [(n//k, "gave the number of teams"), (k - n % k, "found how many more are needed for another team"), (k, "gave the team size")],
             f"{n} ÷ {k} = {n//k} teams with {n%k} left over.")

def h3_times_as_many():
    b, m = R.randint(3, 9), R.choice([2, 3, 4])
    x, y = nm2()
    return Q("Y3-N-14", 5, "Multi-step", f"{x} has {b} shells. {y} has {m} times as many shells as {x}. How many shells do they have altogether?", b + b*m,
             typed=True, typed_wrong=f"{b*m} (gave only {y}'s shells); {b+m} (added instead of multiplying); {b*m+m} (mixed up the numbers)",
             expl=f"{y}: {m} × {b} = {b*m}. Together: {b} + {b*m} = {b+b*m}.")

def h3_two_sided():
    a, b, c = R.randint(4, 9), R.randint(10, 20), R.randint(3, 9)
    ans = b + c - a
    return Q("Y3-A-03", 4, "One-step", f"□ + {a} = {b} + {c}. What number goes in the box?", ans,
             [(b+c, "gave the total of the right side"), (b+c+a, "added all the numbers"), (b-a, "ignored part of the right side")],
             f"The right side is {b} + {c} = {b+c}. What adds to {a} to make {b+c}? {ans}.")

def h3_equal_boxes():
    v, s = R.randint(3, 9), R.randint(1, 6)
    tot = s + 2*v
    return Q("Y3-A-03", 5, "One-step", f"{s} + □ + □ = {tot}. Both boxes hold the same number. What is it?", v,
             [(tot - s, "forgot there are two boxes"), (tot // 2, "halved the total"), (v+1, "made a counting slip")],
             f"{tot} − {s} = {2*v}. Two equal boxes: {2*v} ÷ 2 = {v}.")

def h3_stage_pattern():
    s0, add, k = R.randint(3, 6), R.choice([2, 3, 4]), R.randint(6, 10)
    ans = s0 + (k-1)*add
    return Q("Y3-A-01", 4, "Multi-step", f"Stage 1 of a stick pattern uses {s0} sticks. Each new stage adds {add} more sticks. How many sticks are in stage {k}?", ans,
             [(k*add, f"multiplied {k} × {add} and ignored the start"), (ans+add, "added one stage too many"), (s0+k*add, "counted the first stage twice")],
             f"From stage 1 to stage {k} there are {k-1} jumps of {add}: {s0} + {k-1} × {add} = {ans}.")

MONTHS = [("January", 31), ("March", 31), ("April", 30), ("June", 30), ("August", 31), ("September", 30), ("November", 30)]
NEXT = {"January": "February", "March": "April", "April": "May", "June": "July", "August": "September", "September": "October", "November": "December"}
def h3_calendar_cross():
    m, dm = R.choice(MONTHS); d = R.randint(dm-6, dm-1); k = R.randint(dm-d+1, dm-d+8)
    ans = f"{d+k-dm} {NEXT[m]}"
    return Q("Y3-M-03", 4, "One-step", f"Today is {d} {m}. {m} has {dm} days. What will the date be in {k} days?", ans,
             [(f"{d+k} {m}", "kept counting past the end of the month"), (f"{d+k-dm-1} {NEXT[m]}" if d+k-dm > 1 else f"{d+k-dm+2} {NEXT[m]}", "counted today as day 1" if d+k-dm > 1 else "counted two extra days"), (f"{d+k-dm+1} {NEXT[m]}", "counted one day too many")],
             f"Days left in {m} after today: {dm-d}. {k} − {dm-d} = {k-(dm-d)} more days into {NEXT[m]}: {ans}.", order=False)

def h3_how_long():
    h = R.randint(1, 9); m1 = R.choice([30, 40, 45, 50]); d = R.choice([35, 50, 55, 65, 70, 85])
    e = h*60+m1+d; eh, em = e//60, e % 60
    ans = f"{d//60} hour {d%60} minutes" if d >= 60 else f"{d} minutes"
    w = [(f"{(eh-h)} hour {abs(em-m1)} minutes" if f"{(eh-h)} hour {abs(em-m1)} minutes" != ans else f"{d+40} minutes", "subtracted the hours and minutes separately"),
         (f"{d+40} minutes" if d < 60 else f"{d} minutes", "treated an hour as 100 minutes" if d < 60 else "did not change 60 minutes into an hour"), (f"{d-5} minutes", "counted on in fives and missed one")]
    return Q("Y3-M-05", 5, "One-step", f"A swimming lesson starts at {h}:{m1:02d} and ends at {eh}:{em:02d}. How long is the lesson?", ans, w,
             f"From {h}:{m1:02d} to {h+1}:00 is {60-m1} minutes, then {em} more minutes: {60-m1+em} minutes{'' if d < 60 else ' = ' + ans}.", order=False)

def h3_lshape():
    w_, h_ = R.randint(4, 6), R.randint(3, 5); a, b = R.randint(1, w_-2), R.randint(1, h_-2)
    if R.random() < .5:
        return Q("Y3-M-07", 5, "One-step", f"On grid paper, a {w_} by {h_} rectangle has a {a} by {b} corner cut out, making an L shape. Each square side is 1 cm. What is the perimeter of the L shape?", 2*(w_+h_),
                 [(2*(w_+h_) - 2*min(a, b), "thinks cutting a corner makes the perimeter smaller"), (w_*h_ - a*b, "counted the squares (area)"), (2*(w_+h_) + 2*a, "added the cut edges twice")],
                 f"The two new inside edges replace the two edges cut away, so the perimeter stays {2*(w_+h_)} cm, the same as the rectangle.", unit="cm", diagram="L shape on grid paper")
    return Q("Y3-M-07", 4, "Multi-step", f"On grid paper, a {w_} by {h_} rectangle has a {a} by {b} corner cut out, making an L shape. How many squares are inside the L shape?", w_*h_ - a*b,
             [(w_*h_, "forgot to take away the cut corner"), (2*(w_+h_), "counted around the edge (perimeter)"), (w_*h_ - a - b, "took away the corner's sides instead of its squares")],
             f"Rectangle: {w_} × {h_} = {w_*h_}. Corner: {a} × {b} = {a*b}. {w_*h_} − {a*b} = {w_*h_-a*b}.", diagram="L shape on grid paper")

def h3_stack():
    n, m, k = R.randint(2, 4), R.randint(2, 3), R.randint(2, 3)
    t = n*m*k
    return Q("Y3-S-02", 4, "One-step", f"A solid block is built from cubes. It is {n} cubes long, {m} cubes wide and {k} cubes high. How many cubes are used?", t,
             [(n*m, "counted only the top layer"), (n+m+k, "added the three numbers"), (t - (k-1), "missed hidden cubes")],
             f"Each layer has {n} × {m} = {n*m} cubes. {k} layers: {t}.", diagram="Block of cubes")

def h3_grid_two():
    c, r = R.randint(2, 4), R.randint(2, 4)
    dc, dr = R.randint(1, c), R.randint(1, 5-r)
    place = R.choice(["the tree", "the gate", "the tap", "the swings"])
    ans = f"{COLS[c-dc]}{r+dr}"
    return Q("Y3-S-03", 4, "Multi-step", f"On a grid map, columns A to E go left to right and rows 1 to 5 go bottom to top. {place.capitalize()} is at {COLS[c]}{r}. The treasure is {dc} square{'s' if dc>1 else ''} to the left and {dr} square{'s' if dr>1 else ''} up from {place}. Where is the treasure?", ans,
             [(f"{COLS[min(c+dc,4)]}{r+dr}", "went right instead of left"), (f"{COLS[c-dc]}{r-dr}" if r-dr >= 1 else f"{COLS[c]}{r+dr}", "went down instead of up" if r-dr >= 1 else "forgot to move left"), (f"{COLS[c]}{r+dr}" if r-dr >= 1 else f"{COLS[c-dc]}{r}", "forgot to move left" if r-dr >= 1 else "forgot to move up")],
             f"Left {dc}: {COLS[c]} → {COLS[c-dc]}. Up {dr}: row {r} → row {r+dr}. Answer {ans}.", order=False, diagram="5 × 5 map grid")

WORDS = ["MATH", "HAT", "TOY", "MOM", "WAX", "TAXI", "BOX", "FISH", "JUMP", "HOUSE", "YOUTH", "WHAT", "TRAY", "VOTE"]
def h3_sym_word():
    w = R.choice(WORDS); n = sum(ch in "AHIMOTUVWXY" for ch in w)
    return Q("Y3-S-04", 4, "One-step", f"How many letters in the word {w} have a line of symmetry? (Use capital letters.)", n,
             typed=True, typed_wrong=f"{len(w)} (counted every letter); {max(n-1,0)} (missed one)", expl=f"The letters with a mirror line are: {', '.join(ch for ch in w if ch in 'AHIMOTUVWXY') or 'none'}. That is {n}.")

def h3_table_two():
    cats = R.sample(["apple", "banana", "orange", "grapes", "mango"], 3); v = [R.randint(5, 15) for _ in cats]
    tbl = "; ".join(f"{c} {x}" for c, x in zip(cats, v))
    ans = v[0] + v[1] - v[2]
    if ans <= 0: return None
    return Q("Y3-D-01", 4, "Multi-step", f"Children chose their favourite fruit: {tbl}. How many more children chose {cats[0]} or {cats[1]} than chose {cats[2]}?", ans,
             [(v[0]+v[1], "stopped after adding"), (v[0]+v[1]+v[2], "added all three"), (abs(v[0]-v[2]), f"compared only {cats[0]} and {cats[2]}")],
             f"{cats[0].capitalize()} or {cats[1]}: {v[0]} + {v[1]} = {v[0]+v[1]}. Then {v[0]+v[1]} − {v[2]} = {ans}.")

def h3_half_picture():
    k = R.choice([2, 4, 10]); f = R.randint(2, 5)
    return Q("Y3-D-02", 4, "One-step", f"In a picture graph, each star = {k} books. Mia's row shows {f} whole stars and a half star. How many books did Mia read?", f*k + k//2,
             [(f, "counted whole stars and ignored the key"), (f*k, "ignored the half star"), (f*k + 1, "counted the half star as 1")],
             f"{f} stars × {k} = {f*k}. Half a star = {k//2}. Total {f*k+k//2}.", diagram="Picture graph with half symbol")

def h3_bags():
    r1, b1 = R.randint(3, 6), R.randint(1, 2); r2, b2 = R.randint(1, 3), R.randint(3, 6)
    return Q("Y3-P-01", 4, "One-step", f"Bag A has {r1} red and {b1} blue counters. Bag B has {r2} red and {b2} blue counters. You pick one counter without looking. Which bag gives a better chance of picking red?", "Bag A",
             [("Bag B", "looked at the total, not the red counters"), ("Both are the same", "thinks every bag has an equal chance"), ("You can't tell", "thinks chance can't be compared")],
             f"Bag A is mostly red ({r1} of {r1+b1}); Bag B is mostly blue. So Bag A.", order=False)

H3 = [(h3_backwards_money, "NA"), (h3_teams, "NA"), (h3_times_as_many, "NA"), (h3_two_sided, "NA"), (h3_equal_boxes, "NA"), (h3_stage_pattern, "NA"),
      (h3_calendar_cross, "MG"), (h3_how_long, "MG"), (h3_lshape, "MG"), (h3_stack, "MG"), (h3_grid_two, "MG"), (h3_sym_word, "MG"),
      (h3_table_two, "SP"), (h3_half_picture, "SP"), (h3_bags, "SP")]

# ---------------- new harder Year 5 templates ----------------
def h5_share_cost():
    p, d, k = R.randrange(24, 60, 3), R.randrange(6, 21, 3), R.choice([3])
    if (p+d) % k: return None
    return Q("Y5-N-18", 4, "Multi-step", f"Three friends buy pizza for ${p} and drinks for ${d}. They share the cost equally. How much does each friend pay?", f"${(p+d)//k}",
             [(f"${p//k}" if p % k == 0 else f"${p}", "shared only the pizza"), (f"${p+d}", "gave the total"), (f"${(p+d)//k + 1}", "made a division slip")],
             f"Total ${p} + ${d} = ${p+d}. ${p+d} ÷ 3 = ${(p+d)//3}.")

def h5_rate():
    if R.random() < .5:
        l, m = R.choice([4, 6, 8, 10]), R.choice([2])
        target = l//m * R.randint(5, 12)
        return Q("Y5-N-19", 5, "Multi-step", f"A tap fills {l} litres in {m} minutes. At the same rate, how many minutes will it take to fill {target} litres?", target*m//l,
                 typed=True, typed_wrong=f"{target//l} (forgot it takes {m} minutes for {l} litres); {target*l//m} (multiplied the wrong way)", expl=f"Each minute fills {l//m} L. {target} ÷ {l//m} = {target*m//l} minutes.")
    s, h = R.choice([60, 80, 90, 100]), R.choice([2, 3, 4])
    return Q("Y5-N-19", 4, "One-step", f"A car travels at {s} km each hour. How far does it travel in {h} and a half hours?", s*h + s//2,
             [(s*h, "ignored the half hour"), (s*h + 30, "added 30 for the half hour"), (s*(h+1), "rounded up to a whole hour")],
             f"{h} hours: {s*h} km. Half an hour: {s//2} km. Total {s*h+s//2} km.", unit="km")

def h5_discount_voucher():
    price, p, v = R.choice([40, 60, 80, 120]), R.choice([25, 50]), R.choice([5, 10])
    ans = price - price*p//100 - v
    return Q("Y5-N-09", 5, "Multi-step", f"A game costs ${price}. It is {p}% off, and {nm()} also uses a ${v} voucher. How much is paid?", f"${ans}",
             [(f"${price - price*p//100}", "forgot the voucher"), (f"${price - p - v}", f"took ${p} off instead of {p}%"), (f"${price*p//100 - v}", "used the discount amount as the price")],
             f"{p}% of ${price} = ${price*p//100}. ${price} − ${price*p//100} = ${price-price*p//100}. Then − ${v} = ${ans}.")

def h5_fraction_rest():
    tot = R.choice([24, 36, 48, 60, 72]); a, b = R.choice([(3, 4), (2, 4), (3, 6), (4, 6)])
    walk, bus = tot//a, tot//b
    if walk + bus >= tot: return None
    return Q("Y5-N-05", 5, "Multi-step", f"In a group of {tot} students, 1/{a} walk to school and 1/{b} catch the bus. The rest come by car. How many come by car?", tot - walk - bus,
             typed=True, typed_wrong=f"{walk+bus} (gave walkers plus bus riders); {tot - walk} (forgot the bus riders)", expl=f"Walk: {tot} ÷ {a} = {walk}. Bus: {tot} ÷ {b} = {bus}. Car: {tot} − {walk} − {bus} = {tot-walk-bus}.")

def h5_input_output():
    m, c = R.choice([2, 3, 4, 5]), R.randint(1, 6); x = R.randint(5, 12)
    return Q("Y5-A-04", 5, "Multi-step", f"A number machine multiplies by {m} and then adds {c}. The output is {m*x+c}. What was the input?", x,
             [(m*(m*x+c)+c, "put the output back into the machine"), ((m*x+c)//m, f"divided by {m} but forgot to take away {c} first"), (m*x+c-c, f"took away {c} but did not divide")],
             f"Work backwards: {m*x+c} − {c} = {m*x}, then ÷ {m} = {x}.")

def h5_two_sided_mult():
    a, b = R.choice([(4, 9), (6, 4), (3, 8), (2, 12), (6, 6), (4, 6)]); c = R.choice([d for d in (2, 3, 4, 6, 8, 9, 12) if (a*b) % d == 0 and d not in (a, b)])
    return Q("Y5-A-03", 4, "One-step", f"{c} × □ = {a} × {b}. What is the missing number?", a*b//c,
             [(a*b, "gave the product of the right side"), (a+b, "added the right side"), (a*b - c, "subtracted instead of dividing")],
             f"{a} × {b} = {a*b}. {a*b} ÷ {c} = {a*b//c}.")

def h5_rect_perim():
    W, H = R.randint(10, 20), R.randint(8, 14); a, b = R.randint(2, W-4), R.randint(2, H-4)
    return Q("Y5-M-05", 5, "One-step", f"A {W} m by {H} m garden has a {a} m by {b} m corner removed to make an L shape. What is the perimeter of the L shape?", 2*(W+H),
             [(2*(W+H) - a - b, "took away the cut sides without adding the new edges"), (W*H - a*b, "found the area"), (2*(W+H) + a + b, "added the new edges twice")],
             f"The two new edges are as long as the two edges removed, so the perimeter is still 2 × ({W} + {H}) = {2*(W+H)} m.", unit="m", diagram="L-shaped garden with labelled sides")

def h5_start_time():
    eh, em = R.randint(12, 17), R.choice([5, 10, 20, 25]); dh, dm = R.randint(1, 2), R.choice([30, 40, 45, 50])
    e = eh*60+em; s = e - dh*60 - dm
    ans = gen.t12(s//60, s % 60)
    return Q("Y5-M-06", 5, "One-step", f"A bushwalk ended at {gen.t12(eh, em)}. It took {dh} hour{'s' if dh>1 else ''} and {dm} minutes. What time did it start?", ans,
             [(gen.t12((e + dh*60 + dm)//60, (e+dh*60+dm) % 60), "added instead of working backwards"), (gen.t12((s+60)//60, s % 60), "forgot to borrow an hour"), (gen.t12(s//60, (s % 60 + 10) % 60), "miscounted the minutes")],
             f"Go back {dh} h from {gen.t12(eh, em)}, then back {dm} minutes: {ans}.", order=False)

def h5_mass_left():
    kg, g = R.choice([1.5, 2, 2.5, 3, 1.25]), R.randrange(250, 900, 50)
    tot = int(kg*1000)
    if g >= tot: return None
    return Q("Y5-M-02", 4, "Multi-step", f"A bag holds {kg} kg of flour. {nm()} uses {g} g. How many grams are left?", tot - g,
             [(int(kg*100) - g if int(kg*100) > g else tot + g, "used 100 g in a kilogram" if int(kg*100) > g else "added instead of subtracting"), (abs(int(kg) - g) if kg == int(kg) else tot - g + 100, "did not convert kilograms to grams" if kg == int(kg) else "made a regrouping error"), (tot, "forgot to subtract")],
             f"{kg} kg = {tot} g. {tot} − {g} = {tot-g} g.", unit="g")

def h5_right_angle():
    a = R.randint(20, 70)
    return Q("Y5-M-09", 4, "One-step", f"Two angles together make a right angle. One is {a}°. What is the other?", 90-a,
             [(180-a, "used 180° instead of 90°"), (a, "thinks they are equal"), (360-a, "used a full turn")], f"A right angle is 90°. 90 − {a} = {90-a}°.", unit="°")

def h5_box_cubes():
    l, w, h = R.randint(3, 6), R.randint(2, 5), R.randint(2, 4)
    return Q("Y5-S-01", 4, "One-step", f"A box is {l} cm long, {w} cm wide and {h} cm high. How many 1 cm cubes fill it exactly?", l*w*h,
             [(l*w, "filled only the bottom layer"), (2*(l*w + w*h + l*h), "counted the squares on the outside"), (l+w+h, "added the measurements")],
             f"Bottom layer: {l} × {w} = {l*w}. {h} layers: {l*w*h}.")

def h5_three_turns():
    d = R.randrange(8)
    turns = R.sample([("a quarter turn clockwise", 2), ("a half turn", 4), ("an eighth of a turn anticlockwise", -1), ("a quarter turn anticlockwise", -2), ("an eighth of a turn clockwise", 1)], 3)
    tot = sum(t[1] for t in turns); ans = DIR8[(d+tot) % 8]
    w = [(DIR8[(d + turns[0][1] + turns[1][1]) % 8], "forgot the last turn"), (DIR8[(d - tot) % 8], "turned every turn the wrong way"), (DIR8[(d + tot + 1) % 8], "made one turn an eighth too far"), (DIR8[(d + tot + 4) % 8], "lost track of a half turn")]
    return Q("Y5-S-03", 4, "Multi-step", f"{nm()} faces {DIR8[d]}. They make {turns[0][0]}, then {turns[1][0]}, then {turns[2][0]}. Which way are they facing now?", ans, w,
             f"Track each turn: {DIR8[(d+turns[0][1])%8]}, then {DIR8[(d+turns[0][1]+turns[1][1])%8]}, then {ans}.", order=False)

def h5_two_transforms():
    l = R.choice(["b", "d", "p", "q"])
    flipv = {"b": "d", "d": "b", "p": "q", "q": "p"}; half = {"b": "q", "q": "b", "d": "p", "p": "d"}; fliph = {"b": "p", "p": "b", "d": "q", "q": "d"}
    ans = half[flipv[l]]
    lab = {flipv[l]: "forgot the half turn", half[l]: "forgot the flip", l: "thinks the two moves cancel out", fliph[l]: "flipped top to bottom instead"}
    if ans in lab: lab.pop(ans)
    return Q("Y5-S-05", 5, "Multi-step", f"The lowercase letter {l} is flipped over a vertical mirror line, then turned a half turn. Which letter does it look like now?", ans, list(lab.items()),
             f"Flip: {l} → {flipv[l]}. Half turn: {flipv[l]} → {ans}.", order=False)

def h5_trip_table():
    towns = R.sample(["Ashby", "Bremer", "Cole", "Dunmore"], 3); ab, bc, ac = R.randint(12, 40), R.randint(12, 40), R.randint(15, 60)
    return Q("Y5-D-01", 4, "Multi-step", f"A distance table shows: {towns[0]}–{towns[1]} {ab} km; {towns[1]}–{towns[2]} {bc} km; {towns[0]}–{towns[2]} {ac} km. A bus goes from {towns[0]} to {towns[1]}, then on to {towns[2]}. How far does it travel?", ab+bc,
             [(ac, f"used the direct {towns[0]}–{towns[2]} distance"), (ab+bc+ac, "added every distance"), (abs(ab-bc) if ab != bc else ab, "subtracted")],
             f"{ab} + {bc} = {ab+bc} km.", unit="km", diagram="Distance table")

def h5_chance_fraction():
    r = R.choice([2, 3, 4, 6])
    return Q("Y5-P-01", 4, "One-step", f"A spinner has 12 equal sections. {r} are red. What is the chance of landing on red, as a fraction?", f"{r}/12",
             [(f"{r}/{12-r}", "compared red with not-red"), (f"1/{r}", "put the red count on the bottom"), (f"{12-r}/12", "gave the chance of not red")],
             f"{r} red sections out of 12: {r}/12.", order=False)

H5 = [(h5_share_cost, "NA"), (h5_rate, "NA"), (h5_discount_voucher, "NA"), (h5_fraction_rest, "NA"), (h5_input_output, "NA"), (h5_two_sided_mult, "NA"),
      (h5_rect_perim, "MG"), (h5_start_time, "MG"), (h5_mass_left, "MG"), (h5_right_angle, "MG"), (h5_box_cubes, "MG"), (h5_three_turns, "MG"), (h5_two_transforms, "MG"),
      (h5_trip_table, "SP"), (h5_chance_fraction, "SP")]

def strand_of(skill):
    s = skill.split("-")[1]
    return "NA" if s in "NA" else "MG" if s in "MS" else "SP"

Y3TO5 = {"N-01": "N-01", "N-02": "N-01", "N-03": "N-01", "N-04": "N-11", "N-05": "N-11", "N-06": "N-11", "N-07": "N-12", "N-08": "A-03", "N-09": "N-05", "N-10": "N-05",
         "N-11": "N-17", "N-13": "N-18", "N-14": "N-18", "N-15": "N-04", "A-01": "A-04", "A-02": "A-01", "A-03": "A-02", "A-04": "A-01", "A-05": "A-01",
         "M-01": "M-02", "M-02": "M-01", "M-03": "M-06", "M-04": "M-06", "M-05": "M-06", "M-06": "S-03", "M-07": "M-03", "S-01": "S-01", "S-02": "S-01", "S-03": "S-03", "S-04": "S-04",
         "D-01": "D-01", "D-02": "D-01", "P-01": "P-01", "P-02": "P-01"}

# ---------------- statistics & probability top-up ----------------
def sp3_l1():
    t = R.randint(0, 1)
    if t == 0:
        cats = R.sample(["red", "blue", "green", "yellow"], 3); v = R.sample(range(2, 12), 3); i = R.randrange(3)
        tbl = "; ".join(f"{c} {x}" for c, x in zip(cats, v))
        return Q("Y3-D-01", 1, "One-step", f"Children chose a favourite colour: {tbl}. How many children chose {cats[i]}?", v[i],
                 [(v[(i+1) % 3], "read the wrong row"), (sum(v), "added all the rows"), (v[i]+1, "miscounted")], f"Read the {cats[i]} row: {v[i]}.")
    col = R.choice(["blue", "green", "red"])
    return Q("Y3-P-01", 1, "One-step", f"A box holds only {col} pencils. {nm()} takes one without looking. Taking a {col} pencil is…", "certain",
             [("likely", "thinks it will probably happen"), ("unlikely", "mixed up the words"), ("impossible", "mixed up certain and impossible")], f"Every pencil is {col}, so it must happen: certain.", order=False)

def sp3_l5():
    if R.random() < .5:
        cats = R.sample(["soccer", "netball", "cricket", "swimming", "tennis"], 4); v = [R.randint(3, 9) for _ in cats]; tot = sum(v); i = R.randrange(4)
        shown = "; ".join(f"{c} {'?' if j == i else x}" for j, (c, x) in enumerate(zip(cats, v)))
        return Q("Y3-D-01", 5, "Multi-step", f"{tot} children chose their favourite sport: {shown}. How many chose {cats[i]}?", v[i],
                 typed=True, typed_wrong=f"{tot - v[i]} (added the numbers shown but did not subtract); {tot} (gave the total)", expl=f"Add the known rows: {tot - v[i]}. {tot} − {tot - v[i]} = {v[i]}.")
    k = R.choice([4, 10]); a, b = R.randint(2, 4), R.randint(2, 4)
    tot = a*k + k//2 + b*k
    return Q("Y3-D-02", 5, "Multi-step", f"In a picture graph each apple = {k} apples picked. Monday shows {a} and a half apples; Tuesday shows {b} apples. How many apples were picked on the two days altogether?", tot,
             typed=True, typed_wrong=f"{a+b} (counted pictures, ignored the key); {(a+b)*k} (ignored the half apple); {a+b+1} (counted pictures including the half)", expl=f"Monday: {a} × {k} + {k//2} = {a*k+k//2}. Tuesday: {b} × {k} = {b*k}. Total {tot}.", diagram="Picture graph with half symbol")

def sp3_mid(level):
    def f():
        q = gen.y3_d01() if R.random() < .5 else gen.y3_d02()
        if q: q["diff"] = level if q["diff"] != level and abs(q["diff"]-level) <= 1 else q["diff"]
        return q
    return f

def sp5_l5():
    t = R.randint(0, 2)
    if t == 0:
        cats = R.sample(["bus", "car", "bike", "walk", "train"], 4); v = [R.randint(8, 30) for _ in cats]; tot = sum(v); i = R.randrange(4)
        shown = "; ".join(f"{c} {'?' if j == i else x}" for j, (c, x) in enumerate(zip(cats, v)))
        return Q("Y5-D-01", 5, "Multi-step", f"{tot} students were surveyed about how they get to school: {shown}. How many students chose {cats[i]}?", v[i],
                 typed=True, typed_wrong=f"{tot - v[i]} (added the known rows only); {tot} (gave the total)", expl=f"Known rows add to {tot - v[i]}. {tot} − {tot - v[i]} = {v[i]}.")
    if t == 1:
        r = R.choice([3, 4, 6]); n = R.choice([12, 24])
        sim = {3: "1/4", 4: "1/3", 6: "1/2"}[r] if n == 12 else {3: "1/8", 4: "1/6", 6: "1/4"}[r]
        return Q("Y5-P-01", 5, "One-step", f"A spinner has {n} equal sections and {r} of them are red. Which fraction gives the chance of landing on red?", sim,
                 [(f"{r}/{n-r}", "compared red with not-red"), (f"1/{r}", "put the red count on the bottom"), (f"{n-r}/{n}", "gave the chance of not red")],
                 f"{r}/{n} simplifies to {sim}.", order=False)
    s = R.choice([40, 60, 100]); red = s//4
    return Q("Y5-P-01", 5, "Multi-step", f"A spinner was spun {s} times and landed on red {red} times. Which spinner is it most likely to be?", "1 red section out of 4 equal sections",
             [("1 red section out of 2 equal sections", "expected half the spins to be red"), ("3 red sections out of 4 equal sections", "used the non-red results"), ("1 red section out of 10 equal sections", f"thinks {red} is a small share")],
             f"{red} out of {s} is one quarter, matching 1 red section out of 4.", order=False)

def sp5_l2():
    q = gen.y5_p01() if R.random() < .5 else None
    if q: return q
    k = R.choice([2, 5, 10]); g = R.randint(2, 6)
    return Q("Y5-D-01", 2, "One-step", f"On a column graph, each gridline is worth {k}. A column reaches the {g}th gridline. What value does it show?", g*k,
             [(g, "counted gridlines and ignored the scale"), (g+k, "added instead of multiplying"), (g*k+k, "counted one gridline too many")], f"{g} × {k} = {g*k}.", diagram="Column graph")
