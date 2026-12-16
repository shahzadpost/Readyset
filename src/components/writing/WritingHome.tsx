'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useApp } from '@/components/AppProvider';
import { isWriting, type Child } from '@/lib/types';
import { fmtDate, uid } from '@/lib/util';
import { bandOf, CRITERIA, maxScore, writingMinutes, type WritingAttempt, type WritingPrompt } from '@/lib/writing';
import { useWritingBank } from './useWritingBank';

export const selfTotal = (a: WritingAttempt) => (a.self ? Object.values(a.self).reduce((n, v) => n + v, 0) : null);

/** Starts a writing attempt for a prompt and returns its id. */
export function useStartWriting() {
  const { update } = useApp();
  const router = useRouter();
  return (c: Child, p: WritingPrompt) => {
    const secs = writingMinutes(c.year) * 60;
    const a: WritingAttempt = {
      id: uid(),
      childId: c.id,
      domain: 'writing',
      type: 'writing',
      year: String(c.year),
      prompt: p.id,
      plan: '',
      text: '',
      start: Date.now(),
      done: false,
      remaining: secs,
      total: secs,
    };
    update((s) => {
      // only one unfinished piece of writing at a time
      s.attempts = s.attempts.filter((x) => !(x.childId === c.id && isWriting(x) && !x.done && !x.text.trim()));
      s.attempts.push(a);
    });
    router.push(`/writing/${a.id}`);
  };
}

export function WritingHome() {
  const { state, child: c } = useApp();
  const { bank, error } = useWritingBank();
  const start = useStartWriting();
  if (!c) return null;
  if (error) return <p className="fbk no">{error}</p>;
  if (!bank) return <p className="loading">Loading writing prompts…</p>;

  const mine = state.attempts.filter((a): a is WritingAttempt => a.childId === c.id && isWriting(a));
  const done = mine.filter((a) => a.done).sort((a, b) => (b.end ?? 0) - (a.end ?? 0));
  const paused = mine.find((a) => !a.done);
  const prompts = bank.prompts.filter((p) => p.years.includes(c.year));
  const byId = Object.fromEntries(bank.prompts.map((p) => [p.id, p]));
  const used = new Set(done.map((a) => a.prompt));
  const mins = writingMinutes(c.year);

  // The test picks a prompt the child hasn't written yet, like test day: they don't know the type in advance.
  const surprise = () => {
    const fresh = prompts.filter((p) => !used.has(p.id));
    const pool = fresh.length ? fresh : prompts;
    start(c, pool[Math.floor(Math.random() * pool.length)]);
  };

  const list = (g: 'narrative' | 'persuasive') =>
    prompts
      .filter((p) => p.genre === g)
      .map((p) => (
        <div className="sk" key={p.id}>
          <span>
            <b>{p.title}</b>
            <br />
            <span className="note">{p.task}</span>
            {used.has(p.id) && (
              <>
                {' '}
                <span className="tag g">Written</span>
              </>
            )}
          </span>
          <button className="btn sm alt" onClick={() => start(c, p)}>
            Write
          </button>
        </div>
      ));

  return (
    <>
      <div className="grid2">
        <div className="card">
          {paused ? (
            <>
              <h2>{c.name} has unfinished writing</h2>
              <p>
                <b>{byId[paused.prompt]?.title}</b>, {Math.ceil(paused.remaining / 60)} minutes left.
              </p>
              <div className="actions">
                <Link className="btn yl" href={`/writing/${paused.id}`}>
                  Carry on writing
                </Link>
              </div>
            </>
          ) : (
            <>
              <h2>Writing practice test</h2>
              <p>
                Like NAPLAN: one writing task, {mins} minutes. It could be a story (narrative) or persuasive writing, so{' '}
                {c.name} sees the prompt only when the test starts.
              </p>
              <div className="actions">
                <button className="btn yl" onClick={surprise}>
                  Start a writing test
                </button>
              </div>
            </>
          )}
          <p className="note" style={{ marginTop: 14 }}>
            Suggested timing: about 5 minutes to plan, {mins - 10} minutes to write and 5 minutes to check and fix.
            {c.year === 3 && ' In the real Year 3 test children write on paper; here they type.'}
          </p>
        </div>
        <div className="card">
          <h3>Earlier writing</h3>
          {done.length ? (
            done.map((a) => {
              const p = byId[a.prompt];
              const t = selfTotal(a);
              const ai = a.ai ? Object.values(a.ai.scores).reduce((n, v) => n + v, 0) : null;
              return (
                <div className="sk" key={a.id}>
                  <span>
                    {fmtDate(a.end)} · {p?.title ?? a.prompt}
                    <br />
                    <span className="note">
                      {ai != null
                        ? `AI estimate ${ai} out of ${maxScore(p?.genre ?? 'narrative')}`
                        : t != null
                          ? `Self-check ${t} out of ${maxScore(p?.genre ?? 'narrative')}`
                          : 'Not checked yet'}
                    </span>
                  </span>
                  <Link className="link" href={`/writing/${a.id}`}>
                    Open
                  </Link>
                </div>
              );
            })
          ) : (
            <p className="note">Nothing written yet.</p>
          )}
        </div>
      </div>

      {/* Kept folded so the page stays simple; open for those who want them. */}
      <details className="card fold" style={{ marginTop: 20 }}>
        <summary>
          <h2>Or choose a prompt</h2>
        </summary>
        <p className="note">
          Year {c.year} prompts. {bandOf(c.year) === '35' ? 'Years 3 and 5' : 'Years 7 and 9'} share prompts, as in NAPLAN.
        </p>
        <div className="cols">
          <div>
            <h3>Stories (narrative)</h3>
            {list('narrative')}
          </div>
          <div>
            <h3>Persuasive writing</h3>
            {list('persuasive')}
          </div>
        </div>
      </details>

      <details className="card fold" style={{ marginTop: 20 }}>
        <summary>
          <h3>How NAPLAN Writing is marked</h3>
        </summary>
        <p className="note">
          Markers score 10 things. Stories are marked out of {maxScore('narrative')}, persuasive writing out of{' '}
          {maxScore('persuasive')}. After each piece, {c.name} gets automatic tips and can score their work against each one.
        </p>
        <div className="howto">
          {CRITERIA.narrative.map((k, i) => (
            <div key={k.id + i}>
              <b>
                {k.name}
                {k.id === 'cs' ? ' (or Persuasive devices)' : ''}
              </b>
              {k.what}
            </div>
          ))}
        </div>
      </details>
    </>
  );
}
