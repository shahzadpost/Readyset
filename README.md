# ReadySet

NAPLAN-style practice website for Years 3, 5, 7 and 9 Numeracy. A child takes an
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

Each builder checks set sizes (A1 to F2, 12/14/16/16 questions) and prints the average
difficulty of every set. The comment at the top of each `build.py` explains the text format.
Spelling dictation questions are read aloud by the browser (`say`); reading questions
point at a passage (`p`) shown beside the question. Year 5 and Year 9 reading C sets reuse
the hardest Year 3 and Year 7 passages. Everything is "Draft: awaiting teacher review".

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
New questions are marked "Draft: awaiting teacher review". Practice uses them; change the
status once a teacher has checked them.
