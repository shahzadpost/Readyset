'use client';
import Link from 'next/link';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { speak } from '@/components/QuestionFigure';
import { Zoom } from '@/components/player/icons';
import { domainInfo, hasCalculator, SET_SIZE, testMinutes, THEMES } from '@/lib/config';
import { newTest } from '@/lib/engine/adaptive';

// Start screen, laid out like the NAPLAN Online start screen: the test name, the child's name and one big button.
// Sound check and colour choice sit underneath, as NAPLAN offers them before the test.
export default function PreTest() {
  const { type } = useParams<{ type: string }>();
  const { state, bank, child: c, update } = useApp();
  const router = useRouter();
  const [snd, setSnd] = useState('');
  const [opts, setOpts] = useState(false);
  const valid = type === 'full' || type === 'check';
  useEffect(() => {
    if (!c || !valid) router.replace('/');
  }, [c, valid, router]);
  if (!c || !valid) return null;
  const full = type === 'full';
  const y = c.year;
  const per = full ? SET_SIZE[y] : SET_SIZE[y] / 2;
  const calc = hasCalculator(y, bank.domain);
  const info = domainInfo(bank.domain);
  const note =
    bank.domain === 'numeracy'
      ? calc
        ? `first ${full ? 8 : 4} questions without a calculator, then an on-screen calculator`
        : 'no calculator'
      : bank.domain === 'conventions'
        ? 'spelling questions read the word aloud, so check your sound first'
        : 'read each text, then answer the questions beside it';

  const begin = () => {
    const a = newTest(bank, state.settings, state.attempts, c, type);
    update((s) => {
      s.attempts.push(a);
    });
    router.push(`/test/play/${a.id}`);
  };

  return (
    <div className="startpage">
      <div className="starthead">
        <span className="ib" aria-hidden="true">
          <Zoom size={34} />
        </span>
        <Link className="logo dark" href="/" aria-label="ReadySet home">
          <i />
          ReadySet
        </Link>
      </div>
      <div className="startcard">
        <h1>
          {info.name} {full ? 'Practice Test' : 'Quick Check-up'} Year {y}
        </h1>
        <p className="sname">{c.name}</p>
        <p className="note">
          {per * 3} questions in 3 sections · {testMinutes(state.settings, bank.domain, full ? 'full' : 'check', y)} minutes ·{' '}
          {note}
        </p>
        <button className="bigbtn" onClick={begin}>
          Test
        </button>
      </div>

      <div className="startopts">
        <button className="link" onClick={() => setOpts((o) => !o)} aria-expanded={opts}>
          {opts ? 'Hide sound check and colours' : 'Sound check and colours'}
        </button>
        <Link className="link" href="/test/demo">
          Try the buttons first
        </Link>
        <Link className="link" href={`/learn/${bank.domain}`}>
          Not now
        </Link>
      </div>
      {opts && (
        <div className="startcard small">
          <h3>Sound check</h3>
          <button className="btn alt" onClick={() => speak('Hello! If you can hear me, choose I can hear the sound.', 1)}>
            ▶ Play sound
          </button>
          <div className="radios" style={{ marginTop: 12, justifyContent: 'center' }}>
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
          {snd === 'no' && <p className="note">Check your headphones are plugged in and the volume is up, then press play again.</p>}
          <h3 style={{ marginTop: 20 }}>Background colour</h3>
          <div className="themes" style={{ justifyContent: 'center' }}>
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
      )}
    </div>
  );
}
