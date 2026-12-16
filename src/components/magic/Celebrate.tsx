'use client';
import Link from 'next/link';
import { useEffect, useMemo, useState } from 'react';
import { gainsFrom, RANKS } from '@/lib/engine/rewards';
import { useApp } from '../AppProvider';
import { Companion } from './Companion';
import { BadgeGlyph, StarIcon } from './Icons';

/** Stars, badges and companion growth earned by one finished test or practice set. */
export function Celebrate({ attemptId }: { attemptId: string }) {
  const { state, child, bankOf } = useApp();
  const g = useMemo(
    () => (child ? gainsFrom(state, child, bankOf, attemptId) : null),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [attemptId, child?.id],
  );
  const [shown, setShown] = useState(0);
  useEffect(() => {
    if (!g || g.stars <= 0) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setShown(g.stars);
      return;
    }
    let raf = 0;
    const t0 = performance.now();
    const tick = (t: number) => {
      const k = Math.min(1, (t - t0) / 900);
      setShown(Math.round(g.stars * (1 - Math.pow(1 - k, 3))));
      if (k < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [g]);
  if (!g || !child || g.stars <= 0) return null;
  return (
    <div className="celebrate" role="status">
      <div className="confetti" aria-hidden="true">
        {Array.from({ length: 18 }, (_, i) => (
          <i key={i} style={{ ['--i' as string]: i }} />
        ))}
      </div>
      <div className="earned">
        <StarIcon size={40} />
        <span>+{shown}</span>
        <small>stars</small>
      </div>
      {g.rankUp && (
        <div className="rankup">
          <Companion rank={g.after.rank} size={88} face={child.year <= 5} />
          <span>
            Your companion grew into a <b>{g.rankUp}</b>!
          </span>
        </div>
      )}
      {(g.badges.length > 0 || g.conquered.length > 0) && (
        <div className="newb">
          {g.badges.map((b) => (
            <div className="badge got pop" key={b.id}>
              <span className={`bdisc i-${b.icon}`}>
                <BadgeGlyph icon={b.icon} />
              </span>
              <b>New badge: {b.name}</b>
            </div>
          ))}
          {g.conquered.map((s) => (
            <div className="badge got pop" key={s.skill}>
              <span className="bdisc i-gem">
                <BadgeGlyph icon="gem" />
              </span>
              <b>Skill tamed: {s.name}</b>
            </div>
          ))}
        </div>
      )}
      <p className="note">
        {g.after.stars} stars in total ·{' '}
        <Link className="link" href="/rewards">
          {RANKS[g.after.rank].name}: see rewards
        </Link>
      </p>
    </div>
  );
}
