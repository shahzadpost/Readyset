'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';
import { DOMAINS, domainInfo, LEVELS, NOT_OFFICIAL, RESULTS_AI_ON, SET_SIZE, STATUS_LABEL, STRANDS, testMinutes } from '@/lib/config';
import { order } from '@/lib/engine/adaptive';
import { levelOf, progressScore } from '@/lib/engine/scoring';
import { skillMap, topMistake, type SkillEstimate } from '@/lib/engine/skills';
import { isTest, type TestAttempt } from '@/lib/types';
import { fmtDate } from '@/lib/util';
import { AiFeedback } from './AiFeedback';
import { useApp } from './AppProvider';
import { Overlay, Shell } from './Shell';
import { usePractice } from './usePractice';
import { WritingHome } from './writing/WritingHome';

export function Dashboard({ attemptId }: { attemptId?: string }) {
  const app = useApp();
  const { state, bank, child: c, q, domain, setDomain } = app;
  const router = useRouter();
  const startPractice = usePractice();
  const [soon, setSoon] = useState<string | null>(null);
  // Results first; skill detail and history sit in their own tabs to keep the page simple.
  const [view, setView] = useState<'overview' | 'skills' | 'history'>('overview');
  // A results link opens the dashboard on that test's own area (Numeracy, Reading ...).
  const linked = attemptId ? state.attempts.find((a) => a.id === attemptId) : undefined;
  useEffect(() => {
    if (linked && linked.domain !== domain) setDomain(linked.domain);
  }, [linked, domain, setDomain]);

  useEffect(() => {
    if (!c) router.replace('/add-child');
  }, [c, router]);
  if (!c) return null;

  const domName = domainInfo(domain).name;
  const tests = state.attempts.filter(
    (a): a is TestAttempt =>
      a.childId === c.id && a.done && isTest(a) && a.domain === domain && String(a.year) === String(c.year),
  );
  const last = (attemptId && tests.find((a) => a.id === attemptId)) || tests[tests.length - 1];
  const paused = state.attempts.find(
    (a): a is TestAttempt =>
      a.childId === c.id && !a.done && isTest(a) && a.domain === domain && String(a.year) === String(c.year),
  );
  const m = skillMap(state, bank, c);
  const set = state.settings;
  const dom = DOMAINS.find((d) => d.id === soon);

  let lastCard: React.ReactNode;
  if (!last) {
    lastCard = (
      <div className="card empty">
        <h1>
          Let&apos;s see where {c.name} is at in {domName}
        </h1>
        <p>
          Start with the free quick check-up: {(SET_SIZE[c.year] / 2) * 3} questions, about{' '}
          {testMinutes(set, domain, 'check', c.year)} minutes. It adapts to {c.name} as they go, like the real online test.
        </p>
        <div className="actions" style={{ justifyContent: 'center' }}>
          <Link className="btn yl" href="/test/check">
            Start the quick check-up
          </Link>
          <Link className="btn alt" href="/test/full">
            Full practice test
          </Link>
        </div>
      </div>
    );
  } else {
    const lv = last.type === 'full' && (last.answered ?? 0) >= 30 ? levelOf(last.th!, last.se!, set.levelCuts) : null;
    const inTest = [...new Set(order(last).map((id) => q(id).sk))].map((id) => m[id]).filter(Boolean);
    const strong = inTest.filter((s) => s.p >= 0.6).sort((a, b) => b.p - a.p || b.n - a.n).slice(0, 3);
    const weak = inTest.filter((s) => s.p < 0.75).sort((a, b) => a.p - b.p || b.n - a.n).slice(0, 3);
    const mist = topMistake(state, bank, c);
    const path = last.pathway ?? '';
    const scoreCard = (
      <div className="card">
        <p className="note">
          {fmtDate(last.end)} · {last.type === 'full' ? 'Full practice test' : 'Quick check-up'} · Year {last.year}{' '}
          {domName}
        </p>
        <div className="score">
          <div className="big">
            {last.score}
            <small> out of {last.total}</small>
          </div>
          <div>
            <b>Progress score {progressScore(last.th!)}</b>
            <br />
            <span className="note">
              Path {path.split('').join(' → ')}, {/[DF]/.test(path) ? 'harder' : 'easier'} questions after the first
              section
            </span>
          </div>
        </div>
        {lv ? (
          <div className="lvl">
            <span className="note">Estimated level</span>
            <br />
            <b>
              {lv.lo === lv.hi ? '' : 'Likely '}
              {lv.text}
            </b>
            <p style={{ margin: '6px 0 0' }}>
              {lv.lo === lv.hi
                ? `Based on this practice test, ${c.name} is working at about the level NAPLAN describes as ${lv.text} for Year ${last.year} ${domName.toLowerCase()}.`
                : `${c.name} is close to the ${LEVELS[lv.hi]} boundary. A few more correct answers on harder questions would move them up.`}
            </p>
            <p className="note" style={{ margin: '8px 0 0' }}>
              {NOT_OFFICIAL}
            </p>
          </div>
        ) : (
          <div className="lvl">
            <span className="note">Estimated level</span>
            <p style={{ margin: '4px 0 0' }}>
              {last.type === 'full'
                ? 'Not enough answers yet to estimate a level. Finish a full practice test to see one.'
                : 'The quick check-up shows skills only. Take a full practice test to see an estimated level.'}
            </p>
          </div>
        )}
        <div className="actions">
          <button className="btn yl" onClick={() => startPractice()}>
            Practise what needs work
          </button>
          <Link className="btn alt" href={`/review/${last.id}`}>
            See every question
          </Link>
        </div>
      </div>
    );
    const startCard = (
      <div className="card">
        <h3>Start something</h3>
        <div className="actions" style={{ marginTop: 6 }}>
          <Link className="btn" href="/test/full">
            Full practice test
          </Link>
          <Link className="btn alt" href="/test/check">
            Quick check-up
          </Link>
        </div>
      </div>
    );
    const skillsCard = (
      <div className="card">
        <div className="cols">
          <div>
            <h3>Going well</h3>
            {strong.length ? (
              strong.map((s) => <SkillRow key={s.id} s={s} weak={false} />)
            ) : (
              <p className="note">Not enough answers yet.</p>
            )}
          </div>
          <div>
            <h3>To work on</h3>
            {weak.length ? weak.map((s) => <SkillRow key={s.id} s={s} weak />) : <p className="note">Nothing stands out yet.</p>}
          </div>
        </div>
        {mist && (
          <p className="note" style={{ marginTop: 12 }}>
            Pattern we noticed: often <b>{mist[0]}</b> ({mist[1]} times).
          </p>
        )}
      </div>
    );
    const historyCard = (
      <div className="card">
        <h3>Progress over time</h3>
        {tests.length > 1 ? (
          <>
            <Chart tests={tests} />
            <p className="note">Progress score (0 to 1,000) after each test. Full tests and check-ups use the same scale.</p>
          </>
        ) : (
          <p className="note">Take another test to see a progress line.</p>
        )}
        <h3 style={{ marginTop: 18 }}>Earlier tests</h3>
        {tests
          .slice()
          .reverse()
          .map((a) => (
            <div className="sk" key={a.id}>
              <span>
                {fmtDate(a.end)} · {a.type === 'full' ? 'Full test' : 'Check-up'}
              </span>
              <span>
                <b>
                  {a.score}/{a.total}
                </b>{' '}
                <Link className="link" href={`/results/${a.id}`}>
                  Open
                </Link>
              </span>
            </div>
          ))}
      </div>
    );
    lastCard =
      view === 'skills' ? (
        <div className="stack">{skillsCard}</div>
      ) : view === 'history' ? (
        historyCard
      ) : (
        <>
          <div className="grid2">
            {scoreCard}
            {startCard}
          </div>
          {RESULTS_AI_ON && <AiFeedback a={last} />}
        </>
      );
  }

  return (
    <Shell>
      <div className="wrap">
        <Link className="back plain" href="/learn">
          ← Year {c.year} course
        </Link>
        <div className="domains" role="tablist">
          {DOMAINS.map((d) => (
            <button
              key={d.id}
              className="dom"
              role="tab"
              aria-selected={d.id === domain}
              aria-current={d.id === domain ? 'true' : undefined}
              onClick={() => (d.ready ? router.push(`/learn/${d.id}`) : setSoon(d.id))}
            >
              {d.name}
              {!d.ready && <small>{d.when}</small>}
            </button>
          ))}
        </div>
      </div>
      {domain === 'writing' ? (
        <section className="band">
          <div className="wrap">
            <WritingHome />
          </div>
        </section>
      ) : (
      <>
      <section className="band">
        <div className="wrap">
          {last && (
            <div className="seg" role="tablist" aria-label="What to show">
              {(
                [
                  ['overview', 'Results'],
                  ['skills', 'Skills'],
                  ['history', 'History'],
                ] as const
              ).map(([id, name]) => (
                <button key={id} role="tab" aria-selected={view === id} onClick={() => setView(id)}>
                  {name}
                </button>
              ))}
            </div>
          )}
          {paused && (
            <div
              className="card"
              style={{ marginBottom: 16, display: 'flex', gap: 16, alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap' }}
            >
              <div>
                <b>
                  {c.name} has a paused {paused.type === 'full' ? 'practice test' : 'quick check-up'}.
                </b>
                <br />
                <span className="note">
                  Question {paused.i + 1} of {paused.total}, {Math.ceil(paused.remaining / 60)} minutes left.
                </span>
              </div>
              <Link className="btn yl" href={`/test/play/${paused.id}`}>
                Carry on
              </Link>
            </div>
          )}
          {lastCard}
          {view === 'skills' && (
            <div className="card" style={{ marginTop: 16 }}>
              <h2>Skill map</h2>
              <p className="note">
                Every answer from tests and practice counts. A skill gets a colour only after at least {set.skill.min}{' '}
                answers, so one slip never marks a weakness.
              </p>
              {(bank.strands ?? STRANDS).map((st) => {
                const ids = Object.keys(bank.skills).filter(
                  (id) => skillYear(id) === String(c.year) && bank.skills[id].strand === st,
                );
                if (!ids.length) return null;
                return (
                  <div key={st}>
                    <div className="strand">{st}</div>
                    <div className="skgrid">
                      {ids.map((id) => {
                        const s = m[id] || { status: 'n' as const };
                        return (
                          <div className="skc" key={id}>
                            <span>{bank.skills[id].name}</span>
                            <span style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 6 }}>
                              <span className={`tag ${s.status}`}>{STATUS_LABEL[s.status]}</span>
                              {(s.status === 'r' || s.status === 'a') && (
                                <button className="link" style={{ minHeight: 32, padding: 0 }} onClick={() => startPractice(id)}>
                                  Practise
                                </button>
                              )}
                            </span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
          {view === 'overview' && set.pricing.show && <Pricing />}
        </div>
      </section>
      </>
      )}
      {dom && (
        <Overlay>
          <h2>{dom.name}</h2>
          <p>
            {dom.name} practice is coming {dom.when?.toLowerCase()}. It will use the same test player, results dashboard and
            skill map as the other tests.
          </p>
          <button className="fb go" onClick={() => setSoon(null)}>
            OK
          </button>
        </Overlay>
      )}
    </Shell>
  );
}

/** Year of a skill id: Y3-N-01 (numeracy), C5-S-02 (conventions), R7-L-01 (reading) */
const skillYear = (id: string) => id.match(/^[A-Z](\d)-/)?.[1];

function SkillRow({ s, weak }: { s: SkillEstimate; weak: boolean }) {
  const { bank } = useApp();
  const startPractice = usePractice();
  const st = s.status;
  const label = st === 'n' ? (weak ? 'Possible gap' : 'Looks good') : STATUS_LABEL[st];
  const cls = weak && st === 'n' ? 'a' : st === 'n' ? 'g' : st;
  return (
    <div className="sk">
      <span>
        {bank.skills[s.id]?.name ?? s.id}
        <br />
        <span className={`tag ${cls}`}>{label}</span>{' '}
        <span className="note">
          {s.n} answer{s.n > 1 ? 's' : ''}
        </span>
      </span>
      {weak && (
        <button className="btn sm alt" onClick={() => startPractice(s.id, st === 'n')}>
          {st === 'n' ? 'Check' : 'Practise'}
        </button>
      )}
    </div>
  );
}

function Pricing() {
  const p = useApp().state.settings.pricing;
  const plans = p.plans.filter((x) => x.price !== '');
  return (
    <>
      <h2 style={{ marginTop: 36 }}>Plans</h2>
      <div className="soon">
        {plans.length ? (
          plans.map((x) => (
            <div className="card" key={x.name}>
              <h3>{x.name}</h3>
              <div className="big" style={{ fontSize: 36 }}>
                ${x.price}
                <small>
                  {' '}
                  {p.currency} a {x.period}
                </small>
              </div>
            </div>
          ))
        ) : (
          <p className="note">No prices set yet.</p>
        )}
      </div>
    </>
  );
}

function Chart({ tests }: { tests: TestAttempt[] }) {
  const ref = useRef<SVGSVGElement>(null);
  const [W, setW] = useState(400);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setW(el.clientWidth || 400));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  const H = 190,
    pl = 40,
    pr = 16,
    pt = 14,
    pb = 34;
  const ys = tests.map((a) => progressScore(a.th!));
  const lo = Math.min(...ys, 400) - 20,
    hi = Math.max(...ys, 600) + 20;
  const X = (i: number) => pl + (tests.length < 2 ? 0 : (i * (W - pl - pr)) / (tests.length - 1));
  const Y = (v: number) => pt + ((hi - v) * (H - pt - pb)) / (hi - lo);
  return (
    <svg ref={ref} width="100%" height={H} role="img" aria-label="Progress score across tests">
      {[lo + 20, 500, hi - 20].map((v) => (
        <g key={v}>
          <line x1={pl} x2={W - pr} y1={Y(v)} y2={Y(v)} stroke="var(--line)" />
          <text x={4} y={Y(v) + 4}>
            {Math.round(v)}
          </text>
        </g>
      ))}
      <polyline fill="none" stroke="var(--tl)" strokeWidth={3} points={ys.map((v, i) => `${X(i)},${Y(v)}`).join(' ')} />
      {ys.map((v, i) => (
        <g key={i}>
          <circle cx={X(i)} cy={Y(v)} r={6} fill={i === ys.length - 1 ? 'var(--yl)' : 'var(--tl)'} stroke="var(--bg)" strokeWidth={2} />
          <text x={X(i)} y={H - 10} textAnchor={i === 0 ? 'start' : i === ys.length - 1 ? 'end' : 'middle'}>
            {new Date(tests[i].end!).toLocaleDateString('en-AU', { day: 'numeric', month: 'short' })}
          </text>
        </g>
      ))}
    </svg>
  );
}
