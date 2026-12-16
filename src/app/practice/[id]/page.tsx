'use client';
import { PickSentence } from '@/components/PickSentence';
import Link from 'next/link';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { PassageView, QuestionFigure, speak } from '@/components/QuestionFigure';
import { Celebrate } from '@/components/magic/Celebrate';
import { Shell } from '@/components/Shell';
import { usePractice } from '@/components/usePractice';
import { CalcIcon } from '@/components/player/icons';
import { Calculator } from '@/components/player/Tools';
import { hasCalculator, THEMES } from '@/lib/config';
import { answerPractice, nextPracticeQ } from '@/lib/engine/practice';
import type { PracticeAttempt } from '@/lib/types';

// Targeted practice: right/wrong straight away, a hint on the first miss, then the worked explanation.
export default function Practice() {
  const { id } = useParams<{ id: string }>();
  const { state, bankOf, q, child: c, update } = useApp();
  const router = useRouter();
  const startPractice = usePractice();
  const [typed, setTyped] = useState('');
  const [calcOn, setCalcOn] = useState(false);
  const p = state.attempts.find((x) => x.id === id && 'items' in x) as PracticeAttempt | undefined;
  const bank = bankOf(p?.domain ?? 'numeracy');
  const calcOk = !!c && hasCalculator(c.year, bank.domain);

  useEffect(() => {
    if (!p || !c) router.replace('/');
  }, [p, c, router]);
  if (!p || !c) return null;

  if (p.done) {
    const right = p.items.filter((i) => i.first).length;
    return (
      <Shell magic>
        <section className="sky done">
          <div className="wrap empty">
            <h1>{right >= p.n * 0.7 ? 'Great work!' : 'Good effort!'}</h1>
            <p>
              {right} out of {p.n} right first time, on {p.skills.map((s) => bank.skills[s]?.name ?? s).join(', ')}.
            </p>
            <Celebrate attemptId={p.id} />
            <p className="note">The skill map has been updated.</p>
            <div className="actions" style={{ justifyContent: 'center' }}>
              {p.type !== 'focus' && (
                <button className="btn" onClick={() => startPractice(p.skills[0], true)}>
                  5-question focus check
                </button>
              )}
              <Link className="btn yl" href={`/learn/${p.domain}`}>
                Back to results
              </Link>
            </div>
          </div>
        </section>
      </Shell>
    );
  }

  const cur = p.items[p.items.length - 1];
  const qq = q(cur.id);
  const passage = qq.p ? bank.passages?.[qq.p] : undefined;
  const lock = cur.state === 'right' || cur.state === 'wrong';
  const answer = (v: string) => update(() => answerPractice(bank, p, v));
  const next = () => {
    setTyped('');
    update((s) => {
      if (p.items.length >= p.n) {
        p.done = true;
        p.end = Date.now();
      } else p.items.push({ id: nextPracticeQ(s, bank, p) });
    });
  };
  const quit = () => {
    update((s) => {
      s.attempts = s.attempts.filter((x) => x.id !== p.id);
    });
    router.push(`/learn/${p.domain}`);
  };

  return (
    <div className="player" style={{ ['--tbg' as string]: THEMES[c.theme || 0][1] }}>
      <div className="bar">
        <div className="l">
          <button className="pb" onClick={quit}>
            Stop
          </button>
        </div>
        <div className="qno">
          {p.type === 'focus' ? 'Focus check' : 'Practice'} · {p.items.length} of {p.n}
        </div>
        <div className="r">
          {calcOk && qq.calc !== 'nc' && (
            <button className="ib" aria-pressed={calcOn} aria-label="Calculator" onClick={() => setCalcOn((v) => !v)}>
              <CalcIcon size={30} />
            </button>
          )}
        </div>
      </div>
      <div className="pmain" id="qmain" tabIndex={-1}>
        <div className={passage ? 'qsplit' : undefined}>
        {passage && (
          <div className="qsplit-text" key={passage.id}>
            <PassageView p={passage} />
          </div>
        )}
        <div className={passage ? 'qsplit-q qwrap' : 'qwrap'}>
          <p className="note" style={{ color: '#3d5654' }}>
            {bank.skills[qq.sk]?.name}
          </p>
          {c.year == 3 && bank.domain === 'numeracy' && (
            <button className="say" onClick={() => speak(qq.t)}>
              ▶ Read to me
            </button>
          )}
          {qq.say && (
            <button className="say" onClick={() => speak(qq.say!, 0.8)}>
              ▶ Hear the word
            </button>
          )}
          {calcOk && qq.calc === 'nc' && <p className="ncnote">Try this one without a calculator.</p>}
          <p className="qt">{qq.t}</p>
          <QuestionFigure q={qq} />
          {qq.fmt === 'pick' ? (
            <PickSentence q={qq} v={cur.v} onChange={(k) => !lock && answer(k)} locked={lock} reveal={lock} />
          ) : qq.o.length ? (
            <div className="opts">
              {qq.o.map((o) => (
                <button
                  key={o[0]}
                  className={`opt ${lock && o[0] === qq.a ? 'right' : ''} ${lock && o[0] === cur.v && o[0] !== qq.a ? 'wrong' : ''}`}
                  role="radio"
                  aria-checked={cur.v === o[0]}
                  disabled={lock}
                  onClick={() => answer(o[0])}
                >
                  {o[0]}
                </button>
              ))}
            </div>
          ) : (
            <form
              className="typed"
              onSubmit={(e) => {
                e.preventDefault();
                if (!lock && typed.trim()) answer(typed.trim());
              }}
            >
              <label htmlFor="typed" className="note">
                Type your answer
              </label>
              <input
                id="typed"
                type="text"
                inputMode={qq.fmt === 'text' ? 'text' : 'decimal'}
                autoComplete="off"
                spellCheck={false}
                autoCorrect="off"
                autoCapitalize="off"
                disabled={lock}
                value={lock ? (cur.v ?? '') : typed}
                onChange={(e) => setTyped(e.target.value)}
              />
              {!lock && (
                <button className="fb go" type="submit">
                  Check
                </button>
              )}
            </form>
          )}
          {cur.state === 'right' && (
            <div className="fbk ok">
              <b>That&apos;s right!</b> {qq.ex}
            </div>
          )}
          {cur.state === 'hint' && (
            <div className="fbk hint">
              <b>Not quite. Have another go.</b> {qq.h || 'Read the question again slowly.'}
            </div>
          )}
          {cur.state === 'wrong' && (
            <div className="fbk no">
              <b>The answer is {qq.a}.</b> {qq.ex}
            </div>
          )}
        </div>
        </div>
      </div>
      <div className="foot">
        <span />
        <div className="r">
          {lock && (
            <button className="fb go" onClick={next}>
              {p.items.length >= p.n ? 'See how I went' : 'Next'}
            </button>
          )}
        </div>
      </div>
      {calcOn && calcOk && qq.calc !== 'nc' && <Calculator onClose={() => setCalcOn(false)} />}
    </div>
  );
}
