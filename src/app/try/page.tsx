'use client';
import Link from 'next/link';
import { useEffect, useMemo, useState } from 'react';
import { PlayerView } from '@/components/player/PlayerView';
import { YEAR_LOOK } from '@/components/magic/years';
import { THEMES, YEARS } from '@/lib/config';
import { isRight } from '@/lib/engine/scoring';
import { SAMPLE_PART, samplePart1, samplePart2, sampleResult } from '@/lib/engine/sampleTest';
import type { Answer, QuestionBank, YearLevel } from '@/lib/types';

const MINUTES = 15;

/**
 * Free sample test (no account needed): 12 Numeracy questions in two parts.
 * Part 2 gets harder or easier from part 1, like NAPLAN's adaptive test. Nothing is saved.
 */
export default function TryFree() {
  const [bank, setBank] = useState<QuestionBank | null>(null);
  const [loadErr, setLoadErr] = useState(false);
  const [year, setYear] = useState<YearLevel | null>(null);
  const [ids, setIds] = useState<string[]>([]);
  const [harder, setHarder] = useState<boolean | null>(null);
  const [i, setI] = useState(0);
  const [max, setMax] = useState(0);
  const [answers, setAnswers] = useState<Record<string, Answer>>({});
  const [z, setZ] = useState(1);
  const [hide, setHide] = useState(false);
  const [remaining, setRemaining] = useState(MINUTES * 60);
  const [done, setDone] = useState(false);

  useEffect(() => {
    fetch('/data/numeracy.json')
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then(setBank)
      .catch(() => setLoadErr(true));
  }, []);

  const byId = useMemo(() => new Map(bank?.questions.map((q) => [q.id, q]) ?? []), [bank]);
  const qid = ids[i];
  const playing = !!year && !done && ids.length > 0;

  useEffect(() => {
    if (!qid) return;
    setAnswers((a) => ({ ...a, [qid]: { ...a[qid], seen: 1 } }));
    setMax((m) => Math.max(m, i));
  }, [qid, i]);
  useEffect(() => {
    if (!playing) return;
    const t = setInterval(() => setRemaining((r) => Math.max(0, r - 1)), 1000);
    return () => clearInterval(t);
  }, [playing]);
  useEffect(() => {
    if (playing && remaining === 0) setDone(true);
  }, [playing, remaining]);

  const start = (y: YearLevel) => {
    if (!bank) return;
    setYear(y);
    setIds(samplePart1(bank, y));
    setHarder(null);
    setI(0);
    setMax(0);
    setAnswers({});
    setRemaining(MINUTES * 60);
    setDone(false);
  };

  if (!year || !bank)
    return (
      <TryShell>
        <section className="sky tryhero">
          <div className="wrap">
            <p className="eyebrow">Free sample test · no sign-up</p>
            <h1>Try 12 NAPLAN-style maths questions</h1>
            <p className="lede">
              About 15 minutes. It works like the real online test: after the first 6 questions, the next 6 get harder or
              easier to match your child. At the end you see their score and which skills to work on.
            </p>
            {loadErr ? (
              <p className="fbk no">The questions didn&apos;t load. Please check your connection and reload the page.</p>
            ) : (
              <>
                <h2 className="pickh">Which year is your child in?</h2>
                <div className="trypick">
                  {YEARS.map((y) => (
                    <button key={y} className={`trybtn y${y}`} disabled={!bank} onClick={() => start(y)}>
                      <span>Year {y}</span>
                      <small>{YEAR_LOOK[y].title}</small>
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>
        </section>
      </TryShell>
    );

  if (done) {
    const r = sampleResult(
      bank,
      ids,
      Object.fromEntries(ids.map((id) => [id, answers[id]?.v])),
    );
    const wrong = ids.filter((id) => !isRight(byId.get(id)!, answers[id]?.v));
    return (
      <TryShell>
        <section className="sky tryhero">
          <div className="wrap">
            <p className="eyebrow">Year {year} sample test</p>
            <h1>
              {r.right} out of {r.total}
            </h1>
            <p className="lede">
              {harder === null
                ? 'The test ended before the second part.'
                : harder
                  ? 'A strong first part, so the second part moved to harder questions, just like the real NAPLAN test.'
                  : 'The second part moved to easier questions to find exactly where your child is, just like the real NAPLAN test.'}
            </p>
            <div className="tryres">
              {r.work.length > 0 && (
                <div className="card">
                  <h2>Skills to work on</h2>
                  <ul>
                    {r.work.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </div>
              )}
              {r.strong.length > 0 && (
                <div className="card">
                  <h2>Looking strong</h2>
                  <ul>
                    {r.strong.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
            {wrong.length > 0 && (
              <details className="card fold">
                <summary>
                  <h2>See the worked answers ({wrong.length})</h2>
                </summary>
                <ol className="tryans">
                  {wrong.map((id) => {
                    const q = byId.get(id)!;
                    return (
                      <li key={id}>
                        <p>{q.t}</p>
                        <p className="note">{q.ex}</p>
                      </li>
                    );
                  })}
                </ol>
              </details>
            )}
            <div className="card trycta">
              <h2>Keep going with a free account</h2>
              <p>
                Full adaptive tests in Numeracy, Language conventions, Reading and Writing, practice aimed at the skills
                above, and rewards that keep children coming back.
              </p>
              <div className="actions">
                <Link className="btn yl" href="/?signup=1">
                  Create a parent account
                </Link>
                <button className="btn alt" onClick={() => setYear(null)}>
                  Try another year
                </button>
              </div>
            </div>
            <p className="note">
              A sample of 12 questions gives a rough picture only. It is not an official NAPLAN result.
            </p>
          </div>
        </section>
      </TryShell>
    );
  }

  const section = i < SAMPLE_PART ? 0 : 1;
  const sectionIds = ids.slice(section * SAMPLE_PART, (section + 1) * SAMPLE_PART);
  return (
    <PlayerView
      ids={ids}
      total={SAMPLE_PART * 2}
      i={i}
      max={max}
      answers={answers}
      stageEnd={section === 0 ? SAMPLE_PART - 1 : ids.length - 1}
      section={section}
      sections={2}
      loadedSections={ids.length > SAMPLE_PART ? 2 : 1}
      sectionQids={sectionIds}
      remaining={remaining}
      hideTime={hide}
      z={z}
      year={year}
      bg={THEMES[0][1]}
      getQ={(id) => byId.get(id)!}
      onGo={setI}
      onAnswer={(v) => setAnswers((a) => ({ ...a, [qid]: { ...a[qid], v } }))}
      onFlag={() => setAnswers((a) => ({ ...a, [qid]: { ...a[qid], f: !a[qid]?.f } }))}
      onZoom={setZ}
      onHideTime={setHide}
      onNextSection={() => {
        const right = ids.filter((id) => isRight(byId.get(id)!, answers[id]?.v)).length;
        const p2 = samplePart2(bank, year, ids, right);
        setHarder(p2.harder);
        setIds([...ids, ...p2.ids]);
        setI(SAMPLE_PART);
      }}
      onFinish={() => setDone(true)}
      onPause={() => setYear(null)}
    />
  );
}

function TryShell({ children }: { children: React.ReactNode }) {
  return (
    <>
      <header className="top">
        <div className="wrap">
          <Link className="logo" href="/">
            <i />
            ReadySet
          </Link>
        </div>
      </header>
      <main className="magic">{children}</main>
      <footer>
        <div className="wrap">
          ReadySet is NAPLAN-style practice made by an independent team. NAPLAN is run by ACARA and state and territory test
          authorities, who have not endorsed this site. <Link href="/privacy">Privacy notice</Link> · <Link href="/support">Help and contact</Link>
        </div>
      </footer>
    </>
  );
}
