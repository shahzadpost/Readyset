'use client';
import Link from 'next/link';
import { useApp } from '@/components/AppProvider';
import { Companion } from '@/components/magic/Companion';
import { BadgeGlyph, StarIcon } from '@/components/magic/Icons';
import { useRewards } from '@/components/magic/useRewards';
import { Shell } from '@/components/Shell';
import { RANKS, STARS } from '@/lib/engine/rewards';

export default function RewardsPage() {
  const { child: c } = useApp();
  const rw = useRewards();
  if (!c || !rw) return null;
  const next = RANKS[rw.rank + 1];
  const earned = rw.badges.filter((b) => b.earned).length;
  return (
    <Shell magic>
      <section className={`sky hub y${c.year}`}>
        <div className="wrap">
          <Link className="back" href="/learn">
            ← Year {c.year} course
          </Link>
          <div className="trophyhead">
            <div className="bigcomp">
              <Companion rank={rw.rank} size={180} face={c.year <= 5} />
            </div>
            <div>
              <p className="eyebrow">{c.name}&apos;s companion</p>
              <h1>{RANKS[rw.rank].name}</h1>
              <p className="stars lg">
                <StarIcon size={28} /> {rw.stars} stars
              </p>
              <span className="meter long" aria-hidden="true">
                <i style={{ width: `${Math.round(rw.rankProg * 100)}%` }} />
              </span>
              <p className="lede">{next ? `${rw.toNext} more stars and it grows into a ${next.name}.` : 'Fully grown. Amazing work!'}</p>
            </div>
          </div>
          <ol className="ranks" aria-label="How the companion grows">
            {RANKS.map((r, i) => (
              <li key={r.name} className={i <= rw.rank ? 'got' : ''}>
                <Companion rank={i} size={52} face={false} />
                <span>{r.name}</span>
                <small>{r.at} ★</small>
              </li>
            ))}
          </ol>
        </div>
      </section>
      <section className="wrap hubbody one">
        <h2>
          Badges <span className="note">{earned} of {rw.badges.length}</span>
        </h2>
        <div className="badges">
          {rw.badges.map((b) => (
            <div className={`badge ${b.earned ? 'got' : ''}`} key={b.id}>
              <span className={`bdisc i-${b.icon}`}>
                <BadgeGlyph icon={b.icon} />
              </span>
              <b>{b.name}</b>
              <span className="note">{b.how}</span>
              {!b.earned && (
                <span className="meter thin" aria-label={`${Math.round(b.prog * 100)}% of the way`}>
                  <i style={{ width: `${Math.round(b.prog * 100)}%` }} />
                </span>
              )}
            </div>
          ))}
        </div>
        {rw.conquered.length > 0 && (
          <>
            <h2 style={{ marginTop: 32 }}>Skills tamed</h2>
            <p className="note">Skills that needed work, were practised and are now strong.</p>
            <div className="tamed">
              {rw.conquered.map((s) => (
                <span key={s.skill} className="tag g">
                  {s.name}
                </span>
              ))}
            </div>
          </>
        )}
        <h2 style={{ marginTop: 32 }}>How to earn stars</h2>
        <div className="earn">
          <div>
            <b>{STARS.first} ★</b> each practice answer right first time ({STARS.hint} ★ after a hint)
          </div>
          <div>
            <b>{STARS.setDone} ★</b> for finishing a practice set, plus {STARS.focusPass} ★ for acing a focus check
          </div>
          <div>
            <b>{STARS.conquered} ★</b> when a skill that needed work becomes strong
          </div>
          <div>
            <b>
              {STARS.check} to {STARS.full} ★
            </b>{' '}
            for a quick check-up or a full practice test
          </div>
        </div>
      </section>
    </Shell>
  );
}
