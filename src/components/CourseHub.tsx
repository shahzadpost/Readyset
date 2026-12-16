'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { DOMAINS } from '@/lib/config';
import { RANKS, STARS } from '@/lib/engine/rewards';
import { skillMap } from '@/lib/engine/skills';
import { isTest, type TestAttempt } from '@/lib/types';
import { useApp } from './AppProvider';
import { Companion } from './magic/Companion';
import { DomainGlyph, StarIcon } from './magic/Icons';
import { Tilt } from './magic/Tilt';
import { useRewards } from './magic/useRewards';
import { YEAR_LOOK } from './magic/years';
import { Overlay, Shell } from './Shell';
import { usePractice } from './usePractice';

const DAYS = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];

/** A year's course: the four test areas as tiles, the companion, and quests for skills that need work. */
export function CourseHub() {
  const { state, child: c, bankOf } = useApp();
  const router = useRouter();
  const rw = useRewards();
  const startPractice = usePractice();
  const [soon, setSoon] = useState<string | null>(null);

  useEffect(() => {
    if (!c) router.replace('/add-child');
  }, [c, router]);
  if (!c || !rw) return null;

  const look = YEAR_LOOK[c.year];
  const next = RANKS[rw.rank + 1];
  const dom = DOMAINS.find((d) => d.id === soon);

  return (
    <Shell magic>
      <section className={`sky hub y${c.year}`}>
        <div className="wrap">
          <Link className="back" href="/">
            ← All years
          </Link>
          <div className="hubhead">
            <div>
              <p className="eyebrow">
                Year {c.year} · {look.title}
              </p>
              <h1>{c.name}&apos;s course</h1>
              <p className="lede">Pick a test area. Practise the skills that need work to earn the most stars.</p>
            </div>
            <Link className="compcard" href="/rewards">
              <Companion rank={rw.rank} size={96} face={c.year <= 5} />
              <span>
                <b>{RANKS[rw.rank].name}</b>
                <span className="stars">
                  <StarIcon /> {rw.stars} stars
                </span>
                <span className="meter" aria-hidden="true">
                  <i style={{ width: `${Math.round(rw.rankProg * 100)}%` }} />
                </span>
                <small>{next ? `${rw.toNext} more to become a ${next.name}` : 'Top rank reached!'}</small>
              </span>
            </Link>
          </div>
          <div className="domtiles">
            {DOMAINS.map((d) => {
              const bank = d.ready ? bankOf(d.id) : undefined;
              const ok = bank && bank.domain === d.id;
              const tests = state.attempts.filter(
                (a): a is TestAttempt =>
                  a.childId === c.id && a.done && isTest(a) && a.domain === d.id && String(a.year) === String(c.year),
              );
              const last = tests[tests.length - 1];
              let strong = 0,
                total = 0;
              if (ok) {
                const m = skillMap(state, bank, c);
                const ids = Object.keys(bank.skills).filter((id) => id.match(/^[A-Z](\d)-/)?.[1] === String(c.year));
                total = ids.length;
                strong = ids.filter((id) => m[id]?.status === 'g').length;
              }
              const pct = total ? strong / total : 0;
              const inner = (
                <>
                  <span className="dicon">
                    <DomainGlyph id={d.id} />
                  </span>
                  <span className="dname">{d.name}</span>
                  {d.ready ? (
                    <span className="dmeta">
                      {last ? `Last test ${last.score} / ${last.total}` : 'Start with a quick check-up'}
                    </span>
                  ) : (
                    <span className="dmeta">Coming {d.when?.toLowerCase() ?? 'soon'}</span>
                  )}
                  {d.ready && (
                    <span className="ring" style={{ ['--p' as string]: pct }} aria-label={`${strong} of ${total} skills strong`}>
                      <b>{strong}</b>
                      <small>of {total} strong</small>
                    </span>
                  )}
                </>
              );
              return (
                <Tilt key={d.id} className={`dtile d-${d.id} ${d.ready ? '' : 'later'}`}>
                  {d.ready ? (
                    <Link href={`/learn/${d.id}`}>{inner}</Link>
                  ) : (
                    <button onClick={() => setSoon(d.id)}>{inner}</button>
                  )}
                </Tilt>
              );
            })}
          </div>
        </div>
      </section>

      <section className="wrap hubbody">
        <div className="quests">
          <div className="qhead">
            <h2>Power-up quests</h2>
            <p className="note">
              Each one is the skill that needs the most work in that area. Every right answer earns {STARS.first} stars,
              and turning it into a strong skill earns {STARS.conquered} more.
            </p>
          </div>
          {rw.quests.length ? (
            <div className="qgrid">
              {rw.quests.map((qu) => (
                <div className={`quest ${qu.status}`} key={qu.skill}>
                  <span className="qdom">
                    <DomainGlyph id={qu.domain} size={20} /> {DOMAINS.find((d) => d.id === qu.domain)?.name}
                  </span>
                  <b>{qu.name}</b>
                  <span className="note">{qu.status === 'r' ? 'Needs practice' : 'Almost there'}</span>
                  <button className="btn yl sm" onClick={() => startPractice(qu.skill, false, qu.domain)}>
                    Start quest
                  </button>
                </div>
              ))}
            </div>
          ) : (
            <p className="note">
              Quests appear once {c.name} has done a quick check-up, so we know which skills to power up.
            </p>
          )}
        </div>
        <div className="streak">
          <h3>This week</h3>
          <div className="week">
            {rw.week.map((on, i) => (
              <span key={i} className={on ? 'on' : ''} aria-label={`${DAYS[i]}: ${on ? 'practised' : 'not yet'}`}>
                {DAYS[i]}
              </span>
            ))}
          </div>
          <p className="note">
            {rw.streak > 1
              ? `${rw.streak} days in a row. Keep it going!`
              : 'Practise on a few days in a row to start a streak.'}
          </p>
        </div>
      </section>
      {dom && (
        <Overlay>
          <h2>{dom.name}</h2>
          <p>
            {dom.name} practice is coming {dom.when?.toLowerCase()}. It will use the same test player, results and skill
            map as the other tests.
          </p>
          <button className="fb go" onClick={() => setSoon(null)}>
            OK
          </button>
        </Overlay>
      )}
    </Shell>
  );
}
