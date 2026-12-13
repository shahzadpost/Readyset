'use client';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { QuestionFigure, speak } from '@/components/QuestionFigure';
import { Overlay } from '@/components/Shell';
import { THEMES } from '@/lib/config';
import { advanceStage, finishTest, order, stageOf } from '@/lib/engine/adaptive';
import { isTest, type TestAttempt } from '@/lib/types';

type Dlg = null | 'grid' | 'final' | 'section' | 'finish' | 'timeup';
type Filter = 'all' | 'ans' | 'un' | 'nr' | 'fl';
const ZOOMS = [1, 1.5, 2, 3];

// The test player. Layout follows NAPLAN Online: zoom and timer top left,
// "Question x of y" and grid top centre, Back bottom left, Flag and Next bottom right.
export default function Player() {
  const { id } = useParams<{ id: string }>();
  const { state, bank, q, child: c, update } = useApp();
  const router = useRouter();
  const [dlg, setDlg] = useState<Dlg>(null);
  const [filter, setFilter] = useState<Filter>('all');
  const mainRef = useRef<HTMLDivElement>(null);
  const found = state.attempts.find((x) => x.id === id);
  const a = found && isTest(found) ? (found as TestAttempt) : null;
  const finished = !!a?.done;

  useEffect(() => {
    if (!a || !c) router.replace('/');
    else if (finished && dlg !== 'timeup') router.replace(`/test/done/${id}`);
  }, [a, c, finished, dlg, id, router]);

  // Timer: counts down once a second; when time runs out, the test is submitted.
  const running = !!a && !a.done && dlg !== 'timeup';
  useEffect(() => {
    if (!running) return;
    const t = setInterval(() => {
      update((s) => {
        const x = s.attempts.find((y) => y.id === id) as TestAttempt | undefined;
        if (!x || x.done) return;
        x.remaining--;
        if (x.remaining <= 0) {
          while (x.stages.length < 3) advanceStage(bank, s.settings, s.attempts, x);
          finishTest(bank, x);
          setDlg('timeup');
        }
      });
    }, 1000);
    return () => clearInterval(t);
  }, [running, id, bank, update]);

  // Mark the current question as seen.
  const ids = a ? order(a) : [];
  const qid = a ? ids[a.i] : '';
  useEffect(() => {
    if (!a || !qid) return;
    if (!a.answers[qid]?.seen || a.max < a.i)
      update(() => {
        a.answers[qid] = { ...a.answers[qid], seen: 1 };
        a.max = Math.max(a.max, a.i);
      });
    mainRef.current?.focus();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [qid]);

  if (dlg === 'timeup')
    return (
      <Overlay>
        <h2>Time is up</h2>
        <p>Your answers have been saved and sent.</p>
        <button className="fb go" onClick={() => router.push(`/test/done/${id}`)}>
          OK
        </button>
      </Overlay>
    );
  if (!a || !c || a.done) return null;

  const question = q(qid);
  const ans = a.answers[qid] || {};
  const z = a.z || 1;
  const s = stageOf(a, a.i);
  const stageEnd = a.stages.slice(0, s + 1).reduce((n, x) => n + x.qids.length, 0) - 1;
  const hidden = !!a.hideTime && a.remaining > 600;
  const m = Math.max(0, a.remaining);
  const setAns = (v: string) =>
    update(() => {
      a.answers[qid] = { ...a.answers[qid], v };
    });
  const go = (i: number) =>
    update(() => {
      a.i = i;
    });

  const next = () => {
    if (a.i < stageEnd || s < a.stages.length - 1) return go(a.i + 1);
    if (a.stages.length < 3) setDlg('section');
    else {
      setFilter('all');
      setDlg('final');
    }
  };

  const stageQids = a.stages[s].qids;
  const secFlag = stageQids.filter((x) => a.answers[x]?.f).length;
  const secUn = stageQids.filter((x) => !a.answers[x]?.v).length;

  return (
    <div className="player" style={{ ['--tbg' as string]: THEMES[c.theme || 0][1] }}>
      <div className="bar">
        <div className="l">
          <button className="pb" aria-label="Zoom" onClick={() => update(() => void (a.z = ZOOMS[(ZOOMS.indexOf(z) + 1) % ZOOMS.length]))}>
            {Math.round(z * 100)}%
          </button>
          {z > 1 && (
            <button className="pb" onClick={() => update(() => void (a.z = 1))}>
              Fit
            </button>
          )}
          {!hidden && <span className="timer">{`${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')} left`}</span>}
          <button className="pb" onClick={() => update(() => void (a.hideTime = !hidden))}>
            {hidden ? 'Show time' : 'Hide time'}
          </button>
        </div>
        <div className="qno">
          Question {a.i + 1} of {a.total}
          <button
            className="pb"
            aria-label="Show all questions"
            onClick={() => {
              setFilter('all');
              setDlg('grid');
            }}
          >
            ▦
          </button>
        </div>
        <div className="r">
          <button className="pb" onClick={() => router.push('/')}>
            Pause
          </button>
        </div>
      </div>
      <div className="pmain" id="qmain" tabIndex={-1} ref={mainRef}>
        <div className="qwrap" style={{ ['--z' as string]: z }}>
          {c.year == 3 && (
            <button className="say" onClick={() => speak(question.t)}>
              ▶ Read to me
            </button>
          )}
          <p className="qt">{question.t}</p>
          <QuestionFigure q={question} />
          {question.o.length ? (
            <div className="opts" role="radiogroup">
              {question.o.map((o) => (
                <button key={o[0]} className="opt" role="radio" aria-checked={ans.v === o[0]} onClick={() => setAns(o[0])}>
                  {o[0]}
                </button>
              ))}
            </div>
          ) : (
            <div className="typed">
              <label htmlFor="typed" className="note">
                Type your answer
              </label>
              <input
                id="typed"
                key={qid}
                type="text"
                inputMode="decimal"
                autoComplete="off"
                defaultValue={ans.v || ''}
                onChange={(e) => setAns(e.target.value.trim())}
              />
            </div>
          )}
        </div>
      </div>
      <div className="foot">
        <button className="fb" disabled={a.i === 0} onClick={() => go(a.i - 1)}>
          Back
        </button>
        <div className="r">
          <button
            className="fb flag"
            aria-pressed={!!ans.f}
            onClick={() => update(() => void (a.answers[qid] = { ...a.answers[qid], f: !ans.f }))}
          >
            ⚑ Flag
          </button>
          <button className="fb go" onClick={next}>
            {a.i === stageEnd ? (a.stages.length === 3 ? 'Finish' : 'Next section') : 'Next'}
          </button>
        </div>
      </div>

      {dlg === 'section' && (
        <Overlay>
          <h2>End of section {s + 1}</h2>
          <p>
            You have finished this section of the test. After you click Yes, your answers will be scored and you will move
            to the next section. Are you ready to start the next section?
          </p>
          <p>
            <b>{secFlag}</b> flagged · <b>{secUn}</b> not answered in this section
          </p>
          <div className="actions">
            <button className="fb" onClick={() => setDlg(null)}>
              No, I want to check my answers
            </button>
            <button
              className="fb go"
              onClick={() => {
                update((st) => {
                  advanceStage(bank, st.settings, st.attempts, a);
                  a.i++;
                });
                setDlg(null);
              }}
            >
              Yes, I want to start the next section
            </button>
          </div>
        </Overlay>
      )}

      {(dlg === 'grid' || dlg === 'final') && (
        <Overlay>
          <h2>{dlg === 'final' ? 'Check your answers' : 'Your questions'}</h2>
          <p>
            {ids.filter((x) => a.answers[x]?.f).length} flagged ·{' '}
            {ids.filter((x, i) => i <= a.max && !a.answers[x]?.v).length} not answered
          </p>
          <div className="filters">
            {(
              [
                ['all', 'All'],
                ['ans', 'Answered'],
                ['un', 'Not answered'],
                ['nr', 'Not read'],
                ['fl', 'Flagged'],
              ] as [Filter, string][]
            ).map(([f, l]) => (
              <button key={f} aria-pressed={filter === f} onClick={() => setFilter(f)}>
                {l}
              </button>
            ))}
          </div>
          <div className="sq">
            {Array.from({ length: a.total }, (_, i) => {
              const x = ids[i];
              const r = (x && a.answers[x]) || {};
              const show =
                !x ||
                filter === 'all' ||
                (filter === 'ans' && r.v) ||
                (filter === 'un' && !r.v) ||
                (filter === 'nr' && !r.seen) ||
                (filter === 'fl' && r.f);
              if (!show) return null;
              return (
                <button
                  key={i}
                  disabled={!x || i > a.max}
                  className={`${r.v ? 'ans' : ''} ${r.f ? 'fl' : ''} ${i === a.i ? 'cur' : ''}`}
                  aria-label={`Question ${i + 1}`}
                  onClick={() => {
                    go(i);
                    setDlg(null);
                  }}
                >
                  {i + 1}
                </button>
              );
            })}
          </div>
          <div className="actions">
            {dlg === 'final' && (
              <button className="fb go" onClick={() => setDlg('finish')}>
                Finish
              </button>
            )}
            <button className="fb" onClick={() => setDlg(null)}>
              {dlg === 'final' ? 'Keep checking' : 'Close'}
            </button>
          </div>
        </Overlay>
      )}

      {dlg === 'finish' && (
        <Overlay>
          <h2>Finish the test?</h2>
          <p>Have you finished checking your questions and answers?</p>
          <div className="actions">
            <button className="fb" onClick={() => setDlg('final')}>
              No
            </button>
            <button
              className="fb go"
              onClick={() => {
                // the effect above opens the "Well done" page once the test is marked done
                update(() => finishTest(bank, a));
              }}
            >
              Yes
            </button>
          </div>
        </Overlay>
      )}
    </div>
  );
}
