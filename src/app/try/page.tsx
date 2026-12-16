'use client';
import Link from 'next/link';
import { useEffect, useMemo, useState } from 'react';
import { PlayerView } from '@/components/player/PlayerView';
import { YEAR_LOOK } from '@/components/magic/years';
import { CONTACT_EMAIL, THEMES, YEARS } from '@/lib/config';
import { isRight } from '@/lib/engine/scoring';
import {
  conventionsPick,
  NUM_PART,
  numeracyPart1,
  numeracyPart2,
  readingPick,
  SAMPLE_MINUTES,
  sampleResult,
  type SampleArea,
  type SampleResult,
} from '@/lib/engine/sampleTest';
import type { Answer, Question, QuestionBank, YearLevel } from '@/lib/types';
import { autoTips, bandOf, textStats, type Tip, type WritingBank, type WritingPrompt } from '@/lib/writing';

type Area = SampleArea | 'writing';
const AREAS: Area[] = ['numeracy', 'conventions', 'reading', 'writing'];
const AREA_NAME: Record<Area, string> = {
  numeracy: 'Numeracy',
  conventions: 'Language conventions',
  reading: 'Reading',
  writing: 'Writing',
};
const AREA_INTRO: Record<Area, string> = {
  numeracy:
    '6 maths questions in two parts. After part 1 the test adapts: the next questions get harder or easier, just like the real NAPLAN online test.',
  conventions:
    '4 questions: spelling (one word is read aloud, so turn the sound on), then grammar and punctuation, including tapping the right word in a sentence.',
  reading: 'Read a short text, then answer 4 questions about it. The text stays on screen while you answer.',
  writing: 'Write the opening of a story in about 5 minutes. We check sentences, capitals, full stops, linking words and more.',
};
const AREA_ICON: Record<Area, string> = { numeracy: '+', conventions: 'Aa', reading: 'R', writing: 'W' };

type Banks = { numeracy: QuestionBank; conventions: QuestionBank; reading: QuestionBank; writing: WritingBank };
type Stage =
  | { kind: 'pick' }
  | { kind: 'intro'; area: Area }
  | { kind: 'play'; area: SampleArea }
  | { kind: 'write' }
  | { kind: 'result' };

/**
 * Free sample test (no account needed): a short section in each NAPLAN area.
 * Numeracy adapts after part 1, like NAPLAN's online test. Nothing is saved.
 */
export default function TryFree() {
  const [banks, setBanks] = useState<Banks | null>(null);
  const [loadErr, setLoadErr] = useState(false);
  const [year, setYear] = useState<YearLevel>(3);
  const [stage, setStage] = useState<Stage>({ kind: 'pick' });
  const [ids, setIds] = useState<Record<SampleArea, string[]>>({ numeracy: [], conventions: [], reading: [] });
  const [harder, setHarder] = useState<boolean | null>(null);
  const [answers, setAnswers] = useState<Record<string, Answer>>({});
  const [prompt, setPrompt] = useState<WritingPrompt | null>(null);
  const [text, setText] = useState('');
  const [i, setI] = useState(0);
  const [max, setMax] = useState(0);
  const [z, setZ] = useState(1);
  const [hide, setHide] = useState(false);
  const [remaining, setRemaining] = useState(0);

  useEffect(() => {
    Promise.all(
      (['numeracy', 'conventions', 'reading', 'writing'] as const).map((d) =>
        fetch(`/data/${d}.json`).then((r) => (r.ok ? r.json() : Promise.reject())),
      ),
    )
      .then(([numeracy, conventions, reading, writing]) => setBanks({ numeracy, conventions, reading, writing }))
      .catch(() => setLoadErr(true));
  }, []);

  const byId = useMemo(() => {
    const m = new Map<string, Question>();
    if (banks) for (const b of [banks.numeracy, banks.conventions, banks.reading]) for (const q of b.questions) m.set(q.id, q);
    return m;
  }, [banks]);

  const area = stage.kind === 'play' ? stage.area : null;
  const list = area ? ids[area] : [];
  const qid = list[i];
  const timed = stage.kind === 'play' || stage.kind === 'write';

  useEffect(() => {
    if (!qid) return;
    setAnswers((a) => ({ ...a, [qid]: { ...a[qid], seen: 1 } }));
    setMax((m) => Math.max(m, i));
  }, [qid, i]);
  useEffect(() => {
    if (!timed) return;
    const t = setInterval(() => setRemaining((r) => Math.max(0, r - 1)), 1000);
    return () => clearInterval(t);
  }, [timed]);

  const next = (from: Area) => {
    const k = AREAS.indexOf(from);
    setStage(k + 1 < AREAS.length ? { kind: 'intro', area: AREAS[k + 1] } : { kind: 'result' });
    window.scrollTo(0, 0);
  };
  useEffect(() => {
    if (timed && remaining === 0) next(stage.kind === 'write' ? 'writing' : stage.area);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [timed, remaining]);

  const begin = (y: YearLevel) => {
    if (!banks) return;
    setYear(y);
    setIds({
      numeracy: numeracyPart1(banks.numeracy, y),
      conventions: conventionsPick(banks.conventions, y),
      reading: readingPick(banks.reading, y),
    });
    const band = bandOf(y);
    const ps = banks.writing.prompts.filter((p) => p.band === band && p.genre === 'narrative');
    setPrompt(ps[Math.floor(Math.random() * ps.length)] ?? null);
    setText('');
    setHarder(null);
    setAnswers({});
    setStage({ kind: 'intro', area: 'numeracy' });
  };

  const startArea = (a: Area) => {
    setRemaining(SAMPLE_MINUTES[a] * 60);
    setI(0);
    setMax(0);
    setStage(a === 'writing' ? { kind: 'write' } : { kind: 'play', area: a });
  };

  if (stage.kind === 'pick' || !banks)
    return (
      <TryShell>
        <section className="sky tryhero">
          <div className="wrap">
            <p className="eyebrow">Free sample test · no sign-up</p>
            <h1>Try all four NAPLAN areas free</h1>
            <p className="lede">
              About 25 minutes: Numeracy, Language conventions, Reading and Writing, a few questions each, on the same kind
              of screen as the real online test. At the end you see exactly where your child slipped, why, and how we would
              help them fix it.
            </p>
            {loadErr ? (
              <p className="fbk no">The questions didn&apos;t load. Please check your connection and reload the page.</p>
            ) : (
              <>
                <h2 className="pickh">Which year is your child in?</h2>
                <div className="trypick">
                  {YEARS.map((y) => (
                    <button key={y} className={`trybtn y${y}`} disabled={!banks} onClick={() => begin(y)}>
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

  if (stage.kind === 'intro') {
    const k = AREAS.indexOf(stage.area);
    return (
      <TryShell>
        <section className="sky tryhero">
          <div className="wrap">
            <ol className="trysteps" aria-label="Sections">
              {AREAS.map((a, n) => (
                <li key={a} className={n < k ? 'done' : n === k ? 'now' : ''}>
                  {AREA_NAME[a]}
                </li>
              ))}
            </ol>
            <div className="card tryintro">
              <p className="eyebrow">
                Section {k + 1} of 4 · {SAMPLE_MINUTES[stage.area]} minutes
              </p>
              <h1>{AREA_NAME[stage.area]}</h1>
              <p>{AREA_INTRO[stage.area]}</p>
              <div className="actions">
                <button className="btn yl" onClick={() => startArea(stage.area)}>
                  Start {AREA_NAME[stage.area]}
                </button>
                <button className="btn alt" onClick={() => next(stage.area)}>
                  Skip this section
                </button>
              </div>
            </div>
          </div>
        </section>
      </TryShell>
    );
  }

  if (stage.kind === 'write') {
    return (
      <TryShell>
        <section className="sky tryhero">
          <div className="wrap">
            <p className="eyebrow">Section 4 of 4 · Writing · {Math.ceil(remaining / 60)} min left</p>
            <div className="card trywrite">
              {prompt && (
                <>
                  <h1>{prompt.title}</h1>
                  {prompt.lead.map((l) => (
                    <p key={l}>{l}</p>
                  ))}
                  <p>
                    <b>{prompt.task}</b>
                  </p>
                </>
              )}
              <label htmlFor="trytext" className="note">
                Write the opening of your story: 3 to 6 sentences. Leave an empty line to start a new paragraph.
              </label>
              <textarea
                id="trytext"
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={9}
                spellCheck={false}
                autoCorrect="off"
                autoCapitalize="off"
              />
              <div className="actions">
                <button className="btn yl" onClick={() => next('writing')}>
                  Finish and see results
                </button>
              </div>
            </div>
          </div>
        </section>
      </TryShell>
    );
  }

  if (stage.kind === 'result')
    return (
      <Results
        year={year}
        banks={banks}
        ids={ids}
        answers={answers}
        harder={harder}
        text={text}
        onAgain={() => setStage({ kind: 'pick' })}
      />
    );

  // a test section in the NAPLAN-style player
  const a = stage.area;
  const numeracy = a === 'numeracy';
  const section = numeracy && i >= NUM_PART ? 1 : 0;
  return (
    <PlayerView
      ids={list}
      total={numeracy ? NUM_PART * 2 : list.length}
      i={i}
      max={max}
      answers={answers}
      stageEnd={numeracy && section === 0 ? NUM_PART - 1 : list.length - 1}
      section={section}
      sections={numeracy ? 2 : 1}
      loadedSections={numeracy && list.length > NUM_PART ? 2 : 1}
      sectionQids={numeracy ? list.slice(section * NUM_PART, (section + 1) * NUM_PART) : list}
      remaining={remaining}
      hideTime={hide}
      z={z}
      year={year}
      bg={THEMES[0][1]}
      domain={a}
      getQ={(id) => byId.get(id)!}
      getPassage={(id) => banks.reading.passages?.[id]}
      onGo={setI}
      onAnswer={(v) => setAnswers((x) => ({ ...x, [qid]: { ...x[qid], v } }))}
      onFlag={() => setAnswers((x) => ({ ...x, [qid]: { ...x[qid], f: !x[qid]?.f } }))}
      onZoom={setZ}
      onHideTime={setHide}
      onNextSection={() => {
        const right = list.filter((id) => isRight(byId.get(id)!, answers[id]?.v)).length;
        const p2 = numeracyPart2(banks.numeracy, year, list, right);
        setHarder(p2.harder);
        setIds((x) => ({ ...x, numeracy: [...list, ...p2.ids] }));
        setI(NUM_PART);
      }}
      onFinish={() => next(a)}
      onPause={() => setStage({ kind: 'intro', area: a })}
    />
  );
}

const TEST_AREAS = ['numeracy', 'conventions', 'reading'] as const;

function Results(p: {
  year: YearLevel;
  banks: Banks;
  ids: Record<SampleArea, string[]>;
  answers: Record<string, Answer>;
  harder: boolean | null;
  text: string;
  onAgain: () => void;
}) {
  const [upsell, setUpsell] = useState<string | null>(null);
  const v = (list: string[]) => Object.fromEntries(list.map((id) => [id, p.answers[id]?.v]));
  const res = Object.fromEntries(
    TEST_AREAS.map((a) => [a, sampleResult(p.banks[a], p.ids[a], v(p.ids[a]))]),
  ) as Record<SampleArea, SampleResult>;
  const answered = (a: SampleArea) => p.ids[a].some((id) => p.answers[id]?.v);
  const wrote = !!p.text.trim();
  const stats = textStats(p.text);
  const tips: Tip[] = wrote ? autoTips(stats, 'narrative', p.year).filter((t) => t.c !== 'ide' && t.c !== 'par') : [];
  const writingWork = tips.filter((t) => !t.ok);
  const weakCount = TEST_AREAS.reduce((n, a) => n + (answered(a) ? res[a].work.length : 0), 0) + (writingWork.length ? 1 : 0);

  return (
    <TryShell>
      <section className="sky tryhero">
        <div className="wrap">
          <p className="eyebrow">Year {p.year} sample test results</p>
          <h1>{weakCount ? `We found ${weakCount} skill${weakCount > 1 ? 's' : ''} to work on` : 'A great result'}</h1>
          <div className="tryscores">
            {TEST_AREAS.map((a) => (
              <div key={a} className="tscore">
                <span>{AREA_NAME[a]}</span>
                <b>{answered(a) ? `${res[a].right} / ${res[a].total}` : 'Skipped'}</b>
              </div>
            ))}
            <div className="tscore">
              <span>Writing</span>
              <b>{wrote ? `${stats.words} words` : 'Skipped'}</b>
            </div>
          </div>

          <div className="card tryhow">
            <h2>What happens when a skill needs work</h2>
            <p>This is where ReadySet does its real job. For each skill below, your child would:</p>
            <ol>
              <li>
                <b>Learn it again, step by step.</b> A worked example shows the method, not just the answer.
              </li>
              <li>
                <b>Practise little and often.</b> Short sets start easier and build up, with a hint whenever they are stuck
                and a full explanation after every question.
              </li>
              <li>
                <b>Prove it is fixed.</b> A quick re-check turns the skill from “needs work” to “strong” and earns bonus
                stars, so children can see their own progress.
              </li>
            </ol>
          </div>

          {TEST_AREAS.map((a) =>
            answered(a) ? (
              <div key={a} className="card tryarea">
                <h2>
                  <span className={`aicon a-${a}`} aria-hidden="true">
                    {AREA_ICON[a]}
                  </span>
                  {AREA_NAME[a]}: {res[a].right} out of {res[a].total}
                </h2>
                {a === 'numeracy' && p.harder !== null && (
                  <p className="note">
                    {p.harder
                      ? 'Part 1 went well, so part 2 moved to harder questions, just like NAPLAN does.'
                      : 'Part 1 was tricky, so part 2 moved to easier questions to find exactly where your child is, just like NAPLAN does.'}
                  </p>
                )}
                {res[a].work.length === 0 ? (
                  <p>All correct. In the full version, questions keep getting harder to stretch your child.</p>
                ) : (
                  res[a].work.map((s) => (
                    <div key={s.id} className="skillfix">
                      <div className="skillhead">
                        <h3>{s.name}</h3>
                        <button className="btn yl sm" onClick={() => setUpsell(s.name)}>
                          Practise this skill
                        </button>
                      </div>
                      {s.wrong.map((w) => (
                        <div key={w.id} className="wrongq">
                          <p className="qtext">{w.question}</p>
                          <p className="ans">
                            <span className="tag r">Your answer</span> {w.given || 'No answer'}
                            <span className="tag g">Correct</span> {w.correct}
                          </p>
                          {w.mistake && (
                            <p>
                              <b>Likely slip:</b> {w.mistake}.
                            </p>
                          )}
                          <p>
                            <b>Why:</b> {w.explain}
                          </p>
                          {w.hint && (
                            <p className="note">
                              <b>Tip for next time:</b> {w.hint}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  ))
                )}
                {res[a].strong.length > 0 && (
                  <p className="note">
                    <b>Looking strong:</b> {res[a].strong.join(', ')}
                  </p>
                )}
              </div>
            ) : null,
          )}

          {wrote && (
            <div className="card tryarea">
              <h2>
                <span className="aicon a-writing" aria-hidden="true">
                  {AREA_ICON.writing}
                </span>
                Writing: {stats.words} words, {stats.sentences} sentence{stats.sentences === 1 ? '' : 's'}
              </h2>
              <ul className="tips">
                {tips.map((t) => (
                  <li key={t.text} className={t.ok ? 'ok' : 'no'}>
                    {t.text}
                  </li>
                ))}
              </ul>
              <div className="skillhead">
                <p className="note">
                  In the full version your child writes complete pieces and checks them against all 10 NAPLAN marking
                  criteria.
                </p>
                <button className="btn yl sm" onClick={() => setUpsell('Writing')}>
                  Practise writing
                </button>
              </div>
            </div>
          )}

          <div className="card trycta">
            <h2>Ready to fix these skills?</h2>
            <p>
              Create a parent account to unlock full adaptive tests in all four areas, practice aimed at every skill above,
              progress you can see, and rewards that keep children coming back.
            </p>
            <div className="actions">
              <Link className="btn yl" href="/?signup=1">
                Create a parent account
              </Link>
              <button className="btn alt" onClick={p.onAgain}>
                Try another year
              </button>
            </div>
          </div>
          <p className="note">A short sample gives a rough picture only. It is not an official NAPLAN result.</p>
        </div>
      </section>
      {upsell && (
        <div className="overlay">
          <div className="dlg" role="dialog" aria-modal="true" aria-labelledby="up-h">
            <h2 id="up-h">Practice is in the full version</h2>
            <p>
              Targeted practice for <b>{upsell}</b> comes with a ReadySet parent account: short sets that start easier and
              build up, hints, worked answers, a re-check to prove the skill is fixed, and stars along the way.
            </p>
            <div className="actions">
              <Link className="btn yl" href="/?signup=1">
                Create a parent account
              </Link>
              <button className="btn alt" onClick={() => setUpsell(null)}>
                Not now
              </button>
            </div>
            <p className="note">
              Questions? Email <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>.
            </p>
          </div>
        </div>
      )}
    </TryShell>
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
          authorities, who have not endorsed this site. <Link href="/privacy">Privacy notice</Link> ·{' '}
          <Link href="/support">Help and contact</Link>
        </div>
      </footer>
    </>
  );
}
