'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { YEARS } from '@/lib/config';
import type { YearLevel } from '@/lib/types';
import { useApp } from './AppProvider';
import { Companion } from './magic/Companion';
import { Tilt } from './magic/Tilt';
import { useRewards } from './magic/useRewards';
import { YEAR_LOOK } from './magic/years';
import { Overlay, Shell } from './Shell';

/** Home after signing in: just the four year levels. The child's own year opens their course. */
export function YearHome() {
  const { child: c, update } = useApp();
  const router = useRouter();
  const rw = useRewards();
  const [ask, setAsk] = useState<YearLevel | null>(null);

  useEffect(() => {
    if (!c) router.replace('/add-child');
  }, [c, router]);
  if (!c || !rw) return null;

  return (
    <Shell magic>
      <section className="sky home">
        <div className="wrap">
          <div className="hello">
            <Companion rank={rw.rank} size={84} face={c.year <= 5} />
            <div>
              <p className="eyebrow">Hi {c.name}</p>
              <h1>Where are we heading today?</h1>
            </div>
          </div>
          <div className="years">
            {YEARS.map((y) => {
              const mine = y === c.year;
              const look = YEAR_LOOK[y];
              const body = (
                <>
                  <span className="ytag">{mine ? 'Your year' : 'Switch'}</span>
                  <span className="ynum">
                    <small>Year</small>
                    {y}
                  </span>
                  <span className="yname">{look.title}</span>
                  <span className="yline">{look.line}</span>
                  <i className="orb o1" />
                  <i className="orb o2" />
                </>
              );
              return (
                <Tilt key={y} className={`ytile y${y} ${mine ? 'mine' : ''}`}>
                  {mine ? (
                    <Link href="/learn" aria-label={`Open Year ${y} course`}>
                      {body}
                    </Link>
                  ) : (
                    <button onClick={() => setAsk(y)} aria-label={`Year ${y}: switch ${c.name} to Year ${y}`}>
                      {body}
                    </button>
                  )}
                </Tilt>
              );
            })}
          </div>
        </div>
      </section>
      {ask && (
        <Overlay>
          <h2>Move {c.name} to Year {ask}?</h2>
          <p>
            {c.name} is set up for Year {c.year}. Their Year {c.year} results stay saved and come back if you switch back
            later.
          </p>
          <div className="actions">
            <button
              className="fb go"
              onClick={() => {
                update((s) => {
                  const k = s.children.find((x) => x.id === c.id);
                  if (k) k.year = ask;
                });
                setAsk(null);
                router.push('/learn');
              }}
            >
              Yes, switch to Year {ask}
            </button>
            <button className="fb" onClick={() => setAsk(null)}>
              Stay in Year {c.year}
            </button>
          </div>
        </Overlay>
      )}
    </Shell>
  );
}
