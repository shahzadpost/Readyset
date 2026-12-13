'use client';
import Link from 'next/link';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { speak } from '@/components/QuestionFigure';
import { Shell } from '@/components/Shell';
import { THEMES } from '@/lib/config';
import { newTest } from '@/lib/engine/adaptive';

// Before the test: sound check, colour theme, how the buttons work (same order as NAPLAN Online).
export default function PreTest() {
  const { type } = useParams<{ type: string }>();
  const { state, bank, child: c, update } = useApp();
  const router = useRouter();
  const [snd, setSnd] = useState('');
  const valid = type === 'full' || type === 'check';
  useEffect(() => {
    if (!c || !valid) router.replace('/');
  }, [c, valid, router]);
  if (!c || !valid) return null;
  const full = type === 'full';
  const y = c.year;
  const per = full ? (y == 3 ? 12 : 14) : y == 3 ? 6 : 7;

  const begin = () => {
    const a = newTest(bank, state.settings, state.attempts, c, type);
    update((s) => {
      s.attempts.push(a);
    });
    router.push(`/test/play/${a.id}`);
  };

  return (
    <Shell>
      <section className="band">
        <div className="wrap" style={{ maxWidth: 820 }}>
          <p className="note">
            Year {y} Numeracy · {full ? 'Full practice test' : 'Quick check-up'}
          </p>
          <h1>Ready, {c.name}?</h1>
          <p>
            {per * 3} questions in 3 sections, {state.settings.minutes[full ? 'full' : 'check'][y]} minutes. After each
            section the next one is chosen for you. No calculator.
          </p>
          <div className="card" style={{ margin: '18px 0' }}>
            <h3>1. Sound check</h3>
            <p>Press play. Can you hear the voice?</p>
            <button className="btn alt" onClick={() => speak('Hello! If you can hear me, choose I can hear the sound.', 1)}>
              ▶ Play sound
            </button>
            <div className="radios" style={{ marginTop: 12 }}>
              {[
                ['yes', 'I can hear the sound'],
                ['no', "I can't hear the sound"],
                ['none', "I don't need sound"],
              ].map(([v, l]) => (
                <label key={v}>
                  <input type="radio" name="snd" value={v} checked={snd === v} onChange={() => setSnd(v)} /> {l}
                </label>
              ))}
            </div>
            {snd === 'no' && (
              <p className="note">Check your headphones are plugged in and the volume is up, then press play again.</p>
            )}
          </div>
          <div className="card" style={{ margin: '18px 0' }}>
            <h3>2. Pick your colours</h3>
            <div className="themes">
              {THEMES.map((t, i) => (
                <button
                  key={t[0]}
                  style={{ background: t[1] }}
                  aria-pressed={(c.theme || 0) === i}
                  onClick={() =>
                    update((s) => {
                      s.children.find((k) => k.id === c.id)!.theme = i;
                    })
                  }
                >
                  {t[0]}
                </button>
              ))}
            </div>
          </div>
          <div className="card" style={{ margin: '18px 0' }}>
            <h3>3. How the buttons work</h3>
            <div className="howto">
              <div>
                <b>Top left</b>Make the question bigger, and see or hide the time.
              </div>
              <div>
                <b>Top middle</b>Which question you&apos;re on. The grid shows all your questions.
              </div>
              <div>
                <b>Bottom left</b>Back goes to the last question.
              </div>
              <div>
                <b>Bottom right</b>Flag a question to come back to. Next moves on.
              </div>
            </div>
          </div>
          <div className="actions">
            <button className="btn yl" onClick={begin}>
              Start the test
            </button>
            <Link className="btn alt" href="/">
              Not now
            </Link>
          </div>
        </div>
      </section>
    </Shell>
  );
}
