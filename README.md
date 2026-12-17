# ReadySet

NAPLAN-style practice website for Years 3, 5, 7 and 9: Numeracy, Language conventions, Reading and Writing. A child takes an
adaptive three-section practice test (like NAPLAN Online), then the parent sees
the score, an estimated level range, strong skills, skills to work on, and a
worked explanation for every question. Targeted practice sets are built from the
weakest skills.

> ReadySet is independent. NAPLAN is run by ACARA and state and territory test
> authorities, who have not endorsed this site. All questions are our own.

## Status (first version)

- Year 3 and Year 5 Numeracy: 785 questions (317 practice, 468 in 36 test sets).
- Full practice test and quick check-up, 7 adaptive pathways, Rasch scoring.
- Results dashboard, skill map, every-question review, targeted practice and focus checks.
- Owner settings page: branching rules, level cut-points, skill thresholds, prices.
- Parent accounts (email sign-up with confirmation, password reset), consent
  for each child, results saved in Supabase (Sydney region), and an Account
  page to download data, delete a child or delete the whole account.
  Setup steps: [supabase/README.md](supabase/README.md).
- Without the Supabase settings the site runs in **demo mode**: no login, data
  stays in the browser, with a sample child.

## Run it on your computer

Needs Node.js 20 or later.

```bash
npm install
npm run dev      # open http://localhost:3000
npm test         # scoring, branching and question-bank checks
npm run build    # production build (what Vercel runs)
```

## Deploy

Hosted on Vercel. Every push to `main` deploys automatically; Vercel detects
Next.js, so no settings are needed.

## AI feedback (optional)

**Results feedback is switched off** (`RESULTS_AI_ON = false` in `src/lib/config.ts`). Set it to `true` to bring it back.

On the results page a parent can tap **Get feedback** for a short plain-English summary of the test,
the skills to work on (each with a Practise button), ideas for home and a line for the child. Writing
has its own AI marker. Both are off until the key is set:

1. Create an API key at platform.claude.com (Settings > API keys) and add some credit.
2. In Vercel: Project > Settings > Environment Variables, add `ANTHROPIC_API_KEY` (all environments), then redeploy.

What is sent: year, test area, score, skill names with right/total, and up to 10 missed questions
with the answer given (`src/lib/resultsFeedback.ts`, checked again on the server). No name, ids, dates
or account details. Only signed-in parents can use it (or anyone in demo mode with `AI_DEMO=on`).
Feedback is saved with the test, so each test is sent once. Model: Claude Opus 5.5 at low effort,
roughly 2 to 3 cents per test (change with `RESULTS_AI_MODEL`).

## Where things live

| Path | What it is |
| --- | --- |
| `src/app/` | Pages: dashboard, test player, practice, review, add child, settings |
| `src/components/` | Shared UI and the app data provider |
| `src/lib/engine/` | Test logic: adaptive branching, Rasch scoring, skill estimates, practice choice |
| `src/lib/store/` | Where data is saved (browser now, Supabase later) |
| `src/lib/config.ts` | Test areas (domains), default settings, colour themes |
| `public/data/numeracy.json` | The Numeracy question bank the site loads |
| `content/numeracy/` | Source spreadsheets and the Python scripts that build the bank and draw pictures |
| `public/data/conventions.json`, `reading.json` | The Language conventions and Reading banks |
| `content/conventions/`, `content/reading/` | Original source text for those banks, their builders and review spreadsheets |
| `supabase/` | Database setup for parent accounts, consent and results |
| `tests/` | Automated checks |

## Adding another test area (e.g. Language conventions)

1. Build its question bank as `public/data/<area>.json`, in the same shape as
   `numeracy.json` (`skills`, `questions`, `sets`).
2. In `src/lib/config.ts`, set that area to `ready: true` and give it a `dataUrl`.
3. Every attempt already records its `domain`, so results stay separate.

## Updating Language conventions and Reading

Both banks are written by hand as plain text in `content/<area>/source/` (all original
writing; ACARA papers were used only privately to match skills, format and difficulty).
After editing a source file, rebuild:

    python3 -I content/conventions/generator/build.py public/data/conventions.json content/conventions/conventions-y3-y9-bank.xlsx
    python3 -I content/reading/generator/build.py public/data/reading.json content/reading/reading-y3-y9-bank.xlsx

Source files come in two batches: `*-y3.txt` (first batch) and `*-y3-b.txt` (second
batch, added Dec 2026). The second batch only adds new ids, so ids children have already
answered never change. Conventions now has six test versions per node (A1 to F6); Reading has
six (A1 to F6) plus extra practice passages (set `P`) for weak skills.
Each builder checks set sizes (12/14/16/16 questions) and prints the average
difficulty of every set. The comment at the top of each `build.py` explains the text format.
Language conventions follows the 2008-2016 papers: spelling as highlighted mistake, unmarked
mistake to find and fix, tap-the-misspelt-word (Years 3 and 5) and dictation; grammar and
punctuation in the papers' mix of question types. "Tap the place" questions (`fmt: "pick"`,
answer `w3` = word 3 or `g3` = gap after word 3) come from `source/pick-y*.txt`.
Spelling dictation questions are read aloud by the browser (`say`); reading questions
point at a passage (`p`) shown beside the question. Year 5 and Year 9 reading C sets reuse
the hardest Year 3 and Year 7 passages (F1 to F6). Everything was checked by a teacher and marked "Reviewed by teacher (17 Dec 2026)".

## Numeracy versions 4 to 6

The first three numeracy versions came from the generators in `content/numeracy/generator/`.
Versions 4 to 6 (and extra practice) were added by `add_versions.py`, which keeps every
existing id and writes `content/numeracy/numeracy-versions-4-6-new.xlsx` for review. It
refuses to run twice (it stops if set A4 already exists). After it, re-run `diagrams.py`.
The test engine picks any version it finds for a node, so adding versions needs no code change.

## Writing

Writing is one task, like NAPLAN: a narrative (story) or persuasive prompt, 40 minutes for
Year 3 and 42 minutes for Years 5, 7 and 9. Years 3 and 5 share prompts, and so do Years 7 and 9.
36 original prompts (9 stories + 9 persuasive per pair of years) are written in
`content/writing/build.py`; rebuild after editing:

    python3 -I content/writing/build.py public/data/writing.json content/writing/writing-prompts-y3-y9.xlsx

The writing screen has the prompt, a planning box, a timer and a typing box (spell check off, as
in NAPLAN Online). Afterwards the child sees automatic tips (length, paragraphs, capitals and full
stops, run-on sentences, linking words, repeated words, persuasive language) and scores their work
on the 10 NAPLAN criteria (narrative out of 47, persuasive out of 48). Level descriptions are our own
plain-words summaries (`src/lib/writing.ts`).

**AI marking** (`src/app/api/mark-writing/route.ts`) is off until `ANTHROPIC_API_KEY` is set in
Vercel (optional `WRITING_AI_MODEL`, default `claude-sonnet-5-5`). It then needs a signed-in parent
(or `WRITING_AI_DEMO=on` in demo mode). It sends the child's writing, without their name, to
Anthropic: update the privacy notice before switching it on.

Writing attempts are saved with the other attempts (`domain: 'writing'`; in Supabase the row's
`type` column says `practice` so no database change is needed).

## Updating the Numeracy questions

The bank is built from the spreadsheets in `content/numeracy/`. After a change,
rebuild `numeracy.json`, then run `content/numeracy/generator/diagrams.py` on it
so every "diagram needed" question gets its drawn picture, and copy the result to
`public/data/numeracy.json`. Run `npm test` to check set sizes and answers.

Years 7 and 9 are generated from code templates, which also draw their pictures:

    cd content/numeracy/generator
    python3 -I build79.py ../../../public/data/numeracy.json ../numeracy-y7-y9-bank.xlsx 7 9

This replaces only the Year 7 and 9 questions, skills and sets in the bank and writes the
review spreadsheet. Each test has 18 sets of 16 questions; the first 8 questions of every
A set are the non-calculator part (`nc: true`). In the test, once a child moves past them
they cannot go back, and the on-screen calculator appears in the top bar.
All of these were checked by a teacher and marked "Reviewed by teacher (17 Dec 2026)".
New questions you add later should start as "Draft: awaiting teacher review".
