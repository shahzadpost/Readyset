import json, re, collections
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
b = json.load(open('/tmp/scripts/bank.json'))
def fix(t):
    t = re.sub(r"\b([Aa]) ([aeiouAEIOU])", lambda m: m.group(1)+"n "+m.group(2), t)
    t = re.sub(r"\b1 paw pictures", "1 paw picture", t)
    return t
codes = {}
for line in open('/tmp/scripts/codes.txt'):
    k, v = line.strip().split("\t"); codes[k] = v
wb = Workbook(); ws = wb.active; ws.title = "Questions"
hdr = ["Question id","Year","Skill id","Curriculum code","Difficulty (1-5, teacher estimate)","Format","Steps","Question text","Diagram needed",
       "Option A","Mistake if A","Option B","Mistake if B","Option C","Mistake if C","Option D","Mistake if D","Correct answer","Common typed wrong answers","Worked explanation","Hint","Status","Reviewer","Review date"]
ws.append(hdr)
for q in b:
    opts = q["options"] + [("", "")]*(4-len(q["options"]))
    row = [q["id"], int(q["year"]), q["skill"], codes.get(q["skill"], ""), q["diff"], q["fmt"], q["steps"], fix(q["text"]), q.get("diagram", "")]
    for v, l in opts: row += [v, l]
    row += [q["answer"], q.get("typed_wrong", ""), fix(q["expl"]), q.get("hint", ""), "Reviewed by teacher (13 Dec 2026)", "Teacher (name to add)", "13 Dec 2026"]
    ws.append(row)
for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79"); c.alignment = Alignment(wrap_text=True, vertical="top")
widths = [12,6,10,18,12,14,11,60,28]+[14,26]*4+[14,30,50,26,22,10,12]
for i, w in enumerate(widths): ws.column_dimensions[ws.cell(1, i+1).column_letter].width = w
for r in ws.iter_rows(min_row=2):
    for c in r: c.alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions
s = wb.create_sheet("Summary")
s.append(["Year", "Skill id", "Questions", "Diff 1", "Diff 2", "Diff 3", "Diff 4", "Diff 5", "Typed"])
for y in "35":
    by = collections.defaultdict(list)
    for q in b:
        if q["year"] == y: by[q["skill"]].append(q)
    for k in sorted(by):
        qs = by[k]; d = collections.Counter(q["diff"] for q in qs)
        s.append([int(y), k, len(qs)] + [d.get(i, 0) for i in range(1, 6)] + [sum(q["fmt"] == "Typed answer" for q in qs)])
for c in s[1]: c.font = Font(bold=True)
wb.save('/mnt/project-files/question-bank/numeracy-y3-y5-batch1.xlsx')
print("saved", len(b))
