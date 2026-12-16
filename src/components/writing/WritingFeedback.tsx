'use client';
import Link from 'next/link';
import { useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { supabase } from '@/lib/store/supabase';
import { fmtDate } from '@/lib/util';
import { autoTips, CRITERIA, maxScore, textStats, type AiMark, type WritingAttempt, type WritingPrompt } from '@/lib/writing';
import { PromptCard } from './PromptCard';
import { useStartWriting } from './WritingHome';

const AI_ERRORS: Record<string, string> = {
  'not-configured': 'AI feedback is not switched on for this site yet. Use the self-check below, or ask a teacher to mark it.',
  'sign-in': 'Please sign in again to use AI feedback.',
  'too-short': 'There is not enough writing to mark yet.',
  'ai-failed': 'The AI marker could not finish just now. Please try again in a minute.',
};

// After writing: the piece itself, automatic tips, a 10-criteria self-check, and optional AI feedback.
export function WritingFeedback({ a, p }: { a: WritingAttempt; p: WritingPrompt }) {
  const { update, child: c, remote } = useApp();
  const again = useStartWriting();
  const [busy, setBusy] = useState(false);
  const [aiErr, setAiErr] = useState('');
  const crit = CRITERIA[p.genre];
  const max = maxScore(p.genre);
  const stats = textStats(a.text);
  const tips = autoTips(stats, p.genre, a.year);
  const self = a.self ?? {};
  const selfDone = crit.every((k) => self[k.id] != null);
  const selfTotal = crit.reduce((n, k) => n + (self[k.id] ?? 0), 0);
  const aiTotal = a.ai ? crit.reduce((n, k) => n + (a.ai!.scores[k.id] ?? 0), 0) : 0;

  const setScore = (id: string, v: number) =>
    update(() => {
      a.self = { ...(a.self ?? {}), [id]: v };
    });

  const askAi = async () => {
    setBusy(true);
    setAiErr('');
    try {
      const headers: Record<string, string> = { 'content-type': 'application/json' };
      if (remote) {
        const { data } = await supabase().auth.getSession();
        if (data.session) headers.authorization = `Bearer ${data.session.access_token}`;
      }
      const r = await fetch('/api/mark-writing', {
        method: 'POST',
        headers,
        body: JSON.stringify({ year: Number(a.year), genre: p.genre, title: p.title, task: p.task, text: a.text }),
      });
      const j = await r.json().catch(() => ({ error: 'ai-failed' }));
      if (!r.ok) setAiErr(AI_ERRORS[j.error] ?? AI_ERRORS['ai-failed']);
      else
        update(() => {
          a.ai = j as AiMark;
        });
    } catch {
      setAiErr(AI_ERRORS['ai-failed']);
    }
    setBusy(false);
  };

  return (
    <section className="wrap" style={{ padding: '24px 0 40px' }}>
      <p className="note">
        <Link className="link" href="/learn/writing">
          ← Writing
        </Link>{' '}
        · {fmtDate(a.end)} · Year {a.year} · {p.genre === 'narrative' ? 'Narrative' : 'Persuasive'}
      </p>
      <h1>{p.title}</h1>

      <div className="grid2">
        <div className="card">
          <h3>{c?.name ? `${c.name}'s writing` : 'The writing'}</h3>
          <div className="wout">{a.text.trim() || <span className="note">Nothing was written.</span>}</div>
          <p className="note" style={{ marginTop: 10 }}>
            {stats.words} words · {stats.paragraphs} paragraph{stats.paragraphs === 1 ? '' : 's'} · {stats.sentences} sentence
            {stats.sentences === 1 ? '' : 's'} · {Math.round((a.total - Math.max(0, a.remaining)) / 60)} of {Math.round(a.total / 60)}{' '}
            minutes used
          </p>
          {a.plan.trim() && (
            <details style={{ marginTop: 8 }}>
              <summary>Plan</summary>
              <div className="wout small">{a.plan}</div>
            </details>
          )}
          <details style={{ marginTop: 8 }}>
            <summary>The prompt</summary>
            <PromptCard p={p} />
          </details>
        </div>
        <div className="card">
          <h3>Quick checks</h3>
          <p className="note">Found automatically. They point to things to look at; they are not marks.</p>
          <ul className="tips">
            {tips.map((t, i) => (
              <li key={i} className={t.ok ? 'ok' : 'no'}>
                <span className="note">{crit.find((k) => k.id === t.c)?.name}</span>
                <br />
                {t.text}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <h2>AI feedback</h2>
        {a.ai ? (
          <>
            <div className="score">
              <div className="big">
                {aiTotal}
                <small> out of {max}</small>
              </div>
              <p style={{ flex: 1, minWidth: 220 }}>{a.ai.overall}</p>
            </div>
            {a.ai.next.length > 0 && (
              <>
                <h3>Next time, try to</h3>
                <ul>
                  {a.ai.next.map((n) => (
                    <li key={n}>{n}</li>
                  ))}
                </ul>
              </>
            )}
            <p className="note">
              An AI estimate against the 10 criteria, for practice only. It is not an official NAPLAN result, and a teacher may
              mark differently.
            </p>
          </>
        ) : (
          <>
            <p>Get a score for each of the 10 criteria, with comments and next steps.</p>
            <button className="btn" onClick={askAi} disabled={busy || stats.words < 10}>
              {busy ? 'Marking…' : 'Get AI feedback'}
            </button>
            {aiErr && <p className="fbk hint">{aiErr}</p>}
          </>
        )}
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <h2>Check it yourself</h2>
        <p className="note">
          Read the writing again. For each of the 10 criteria, pick the description that fits best. A parent or teacher can do
          this too.
        </p>
        <ol className="rubric">
          {crit.map((k) => (
            <li key={k.id}>
              <fieldset>
                <legend>
                  <b>{k.name}</b> <span className="note">{k.what}</span>
                  {a.ai && (
                    <span className="aiscore">
                      AI: {a.ai.scores[k.id]} of {k.levels.length - 1}
                      {a.ai.comments[k.id] ? ` · ${a.ai.comments[k.id]}` : ''}
                    </span>
                  )}
                </legend>
                {k.levels.map((l, v) => (
                  <label key={v} className="lv">
                    <input type="radio" name={k.id} checked={self[k.id] === v} onChange={() => setScore(k.id, v)} />
                    <span className="n">{v}</span>
                    <span>{l}</span>
                  </label>
                ))}
              </fieldset>
            </li>
          ))}
        </ol>
        <p className="lvl">
          <span className="note">Self-check total</span>
          <br />
          <b>
            {selfTotal} out of {max}
          </b>
          {!selfDone && <span className="note"> (still to score: {crit.filter((k) => self[k.id] == null).length})</span>}
        </p>
      </div>

      <div className="actions">
        {c && (
          <button className="btn yl" onClick={() => again(c, p)}>
            Write this one again
          </button>
        )}
        <Link className="btn alt" href="/learn/writing">
          Back to Writing
        </Link>
      </div>
      <p className="note" style={{ marginTop: 16 }}>
        Writing prompts are new and still being checked by a teacher.
      </p>
    </section>
  );
}
