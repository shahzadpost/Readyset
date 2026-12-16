'use client';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useApp } from '@/components/AppProvider';
import { PassageView, QuestionFigure } from '@/components/QuestionFigure';
import { Shell } from '@/components/Shell';
import { order } from '@/lib/engine/adaptive';
import { answerText, isRight, mistakeOf } from '@/lib/engine/scoring';
import { isTest } from '@/lib/types';
import { fmtDate } from '@/lib/util';

// Every question from a test, with the child's answer, the right answer and a worked explanation.
export default function Review() {
  const { id } = useParams<{ id: string }>();
  const { state, bankOf, q, child } = useApp();
  const a = state.attempts.find((x) => x.id === id);
  if (!a || !isTest(a) || !a.done) return null;
  const bank = bankOf(a.domain);
  const ids = order(a);
  return (
    <Shell>
      <section className="wrap" style={{ paddingTop: 28 }}>
        <Link className="link" href={`/results/${a.id}`}>
          ← Back to results
        </Link>
        <h1>Every question</h1>
        <p className="note">
          {fmtDate(a.end)} · {a.score} out of {a.total} · Path {(a.pathway ?? '').split('').join(' → ')}
        </p>
        {a.stages.map((s, si) => (
          <div key={si}>
            <h3 style={{ marginTop: 22 }}>
              Section {si + 1}{' '}
              <span className="note">
                (set {s.set}
                {si ? `, chosen after ${s.branchScore} right in section ${si}` : ''})
              </span>
            </h3>
            <ul className="qlist">
              {s.qids.map((qid) => {
                const qq = q(qid);
                const v = a.answers[qid]?.v;
                const ok = isRight(qq, v);
                const mk = mistakeOf(qq, v);
                return (
                  <li key={qid}>
                    <details>
                      <summary>
                        <span className={`mk ${ok ? 'y' : 'x'}`} aria-label={ok ? 'Right' : 'Not right'}>
                          {ok ? '✓' : '✗'}
                        </span>
                        <span>
                          <b>Q{ids.indexOf(qid) + 1}.</b> {qq.t.length > 90 ? qq.t.slice(0, 88) + '…' : qq.t}
                        </span>
                      </summary>
                      <div className="qbody">
                        {qq.p && bank.passages?.[qq.p] && (
                          <details className="ptext">
                            <summary>Show the text: {bank.passages[qq.p].title}</summary>
                            <PassageView p={bank.passages[qq.p]} />
                          </details>
                        )}
                        <p>{qq.t}</p>
                        <QuestionFigure q={qq} />
                        <p>
                          {child?.name}&apos;s answer: <b>{answerText(qq, v) || 'Not answered'}</b>
                          {!ok && (
                            <>
                              {' '}
                              · Right answer: <b>{answerText(qq, qq.a)}</b>
                            </>
                          )}
                        </p>
                        {mk && <p className="note">Likely mistake: {mk}</p>}
                        <div className="ex">
                          <b>{bank.domain === 'numeracy' ? 'How to solve it' : 'Why'}</b>
                          <br />
                          {qq.ex}
                        </div>
                        <p className="note" style={{ marginTop: 8 }}>
                          Skill: {bank.skills[qq.sk]?.name ?? qq.sk} · Difficulty {qq.d} of 5
                        </p>
                      </div>
                    </details>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </section>
    </Shell>
  );
}
