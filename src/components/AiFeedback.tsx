'use client';
import { useState } from 'react';
import { levelOf } from '@/lib/engine/scoring';
import { skillMap } from '@/lib/engine/skills';
import { buildSummary, type ResultsFeedback } from '@/lib/resultsFeedback';
import { supabase } from '@/lib/store/supabase';
import type { TestAttempt } from '@/lib/types';
import { useApp } from './AppProvider';
import { usePractice } from './usePractice';

const ERRORS: Record<string, string> = {
  'not-configured': 'AI feedback is not switched on for this site yet.',
  'sign-in': 'Please sign in again to get AI feedback.',
  busy: 'Lots of people are asking right now. Please try again in a minute.',
  'ai-failed': 'The AI helper could not finish just now. Please try again in a minute.',
};

export const AI_NOTE =
  'Written by an AI helper from this practice test only. It can get things wrong, and it is not an official NAPLAN result.';

/** Plain-English feedback on one finished test, asked for by the parent and saved with the test. */
export function AiFeedback({ a }: { a: TestAttempt }) {
  const { state, bank, child: c, q, update, remote } = useApp();
  const startPractice = usePractice();
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  if (!c) return null;
  const fb = a.aiFb;

  const ask = async () => {
    setBusy(true);
    setErr('');
    try {
      const lv = a.type === 'full' && (a.answered ?? 0) >= 30 ? levelOf(a.th!, a.se!, state.settings.levelCuts) : null;
      const summary = buildSummary(a, q, (id) => bank.skills[id], skillMap(state, bank, c), lv);
      const headers: Record<string, string> = { 'content-type': 'application/json' };
      if (remote) {
        const { data } = await supabase().auth.getSession();
        if (data.session) headers.authorization = `Bearer ${data.session.access_token}`;
      }
      const r = await fetch('/api/results-feedback', { method: 'POST', headers, body: JSON.stringify(summary) });
      const j = await r.json().catch(() => ({ error: 'ai-failed' }));
      if (!r.ok) setErr(ERRORS[j.error] ?? ERRORS['ai-failed']);
      else
        update((s) => {
          const t = s.attempts.find((x) => x.id === a.id) as TestAttempt | undefined;
          if (t) t.aiFb = j as ResultsFeedback;
        });
    } catch {
      setErr(ERRORS['ai-failed']);
    }
    setBusy(false);
  };

  const idOf = (name: string) => Object.keys(bank.skills).find((id) => bank.skills[id].name === name);

  return (
    <div className="card aifb" style={{ marginTop: 16 }}>
      <h3>
        Feedback on this test <span className="tag n aitag">AI</span>
      </h3>
      {!fb ? (
        <>
          <p>
            Get a short, plain-English summary of how {c.name} went, what to practise next and quick ideas for home.
          </p>
          <p className="note">
            Only the score, skill names and missed questions are sent to our AI helper (Claude, by Anthropic). Never{' '}
            {c.name}&apos;s name or your details.
          </p>
          <div className="actions">
            <button className="btn" onClick={ask} disabled={busy}>
              {busy ? 'Writing feedback…' : 'Get feedback'}
            </button>
          </div>
          {err && (
            <p className="note" role="alert" style={{ marginTop: 10 }}>
              {err}
            </p>
          )}
        </>
      ) : (
        <>
          <p>{fb.forParent}</p>
          {fb.strengths.length > 0 && (
            <>
              <h4>Going well</h4>
              <ul>
                {fb.strengths.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </>
          )}
          {fb.focus.length > 0 && (
            <>
              <h4>What to work on</h4>
              {fb.focus.map((f) => {
                const id = idOf(f.skill);
                return (
                  <div className="sk" key={f.skill}>
                    <span>
                      <b>{f.skill}</b>
                      <br />
                      {f.why} <span className="note">{f.tip}</span>
                    </span>
                    {id && (
                      <button className="btn sm alt" onClick={() => startPractice(id)}>
                        Practise
                      </button>
                    )}
                  </div>
                );
              })}
            </>
          )}
          {fb.atHome.length > 0 && (
            <>
              <h4>Try at home</h4>
              <ul>
                {fb.atHome.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </>
          )}
          {fb.forChild && (
            <div className="lvl" style={{ marginTop: 14 }}>
              <span className="note">For {c.name}</span>
              <p style={{ margin: '4px 0 0' }}>{fb.forChild}</p>
            </div>
          )}
        </>
      )}
      <p className="note" style={{ marginTop: 10 }}>
        {AI_NOTE}
      </p>
    </div>
  );
}
