import sys, json, random, collections, re
sys.path.insert(0, '/tmp/scripts')
from gen2 import strand_of
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
R = random.Random(7)
out = json.load(open('/tmp/scripts/pool2_final.json'))
codes = dict(l.strip().split("\t") for l in open('/tmp/scripts/codes.txt'))
def fix(t):
    t = re.sub(r"\b([Aa]) ([aeiouAEIOU])", lambda m: m.group(1)+"n "+m.group(2), t)
    return re.sub(r"\b1 paw pictures", "1 paw picture", t)
REV = "Reviewed by teacher (13 Dec 2026)"
SN0 = {"NA": "Number and algebra", "MG": "Measurement and space", "SP": "Statistics and probability"}
order = {"3": {}, "5": {}}
sets = []
for y in "35":
    out[y].sort(key=lambda q: q["id"])
    for q in sorted(out[y], key=lambda q: (q["set"], q["pos"])):
        sets.append((y, q["set"], q["pos"], q["id"], q["diff"], q["skill"], strand_of(q["skill"])))
wb = Workbook(); ws = wb.active; ws.title = "Test questions"
hdr = ["Question id", "Year", "Test set", "Position in set", "Skill id", "Curriculum code", "Difficulty (1-5)", "Strand", "Thinking type", "Format", "Steps", "Question text", "Diagram needed",
       "Option A", "Mistake if A", "Option B", "Mistake if B", "Option C", "Mistake if C", "Option D", "Mistake if D", "Correct answer", "Common typed wrong answers", "Worked explanation", "Hint", "Link item (also Year 3 level)", "Pool", "Status", "Reviewer", "Review date"]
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
        row += [q["answer"], q.get("typed_wrong", ""), fix(q["expl"]), q.get("hint", ""), "Yes, from " + q["shared_from"] if q.get("shared_from") else "", "Test only (not used in practice)", REV, "Teacher (name to add)", "13 Dec 2026"]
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
s5 = wb.create_sheet("Spare questions (practice)")
s5.append(["Question id (old)", "Year", "Skill id", "Difficulty (1-5)", "Format", "Question text", "Options", "Correct answer", "Worked explanation", "Note"])
for q in json.load(open('/tmp/scripts/spares.json')):
    s5.append([q["id"], int(q["year"]), q["skill"], q["diff"], q["fmt"], fix(q["text"]), " | ".join(v for v, _ in q.get("options") or []), q["answer"], fix(q["expl"]), "Swapped out of the test sets for a data/chance question; reviewed, can be used for practice"])
for sh in (s2, s3, s4, s5):
    for c in sh[1]: c.font = Font(bold=True)
wb.save('/mnt/project-files/question-bank/numeracy-y3-y5-batch2-test-sets.xlsx'); print("saved")
