'use client';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { Shell, Overlay } from '@/components/Shell';
import { useWritingBank } from '@/components/writing/useWritingBank';
import { PromptCard } from '@/components/writing/PromptCard';
import { WritingFeedback } from '@/components/writing/WritingFeedback';
import { THEMES } from '@/lib/config';
import { isWriting } from '@/lib/types';
import { bandOf, wordCount, type WritingAttempt, type WritingPrompt } from '@/lib/writing';

export default function WritingPage() {
  const { id } = useParams<{ id: string }>();
  const { state, child: c } = useApp();
  const router = useRouter();
  const { bank, error } = useWritingBank();
  const found = state.attempts.find((x) => x.id === id);
  const a = found && isWriting(found) ? found : null;
  useEffect(() => {
    if (!a || !c) router.replace('/');
  }, [a, c, router]);
  if (!a || !c) return null;
  if (error) return <p className="fbk no">{error}</p>;
  if (!bank) return <p className="loading">Loading…</p>;
  const p = bank.prompts.find((x) => x.id === a.prompt);
  if (!p) return <p className="fbk no">This writing prompt is no longer available.</p>;
  if (a.done)
    return (
      <Shell>
        <WritingFeedback a={a} p={p} />
      </Shell>
    );
  return <Writer a={a} p={p} plan={bank.plan[p.genre][bandOf(a.year)]} />;
}

const mmss = (s: number) => `${Math.floor(Math.max(0, s) / 60)}:${String(Math.max(0, s) % 60).padStart(2, '0')}`;

// The writing screen: prompt on the left, plan and writing box on the right, timer at the top.
// Spell check and autocorrect are off, as in NAPLAN Online.
function Writer({ a, p, plan }: { a: WritingAttempt; p: WritingPrompt; plan: [string, string][] }) {
  const { update, child: c } = useApp();
  const router = useRouter();
  const [text, setText] = useState(a.text);
  const [planText, setPlanText] = useState(a.plan);
  const [hide, setHide] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [timeUp, setTimeUp] = useState(false);
  const [tab, setTab] = useState<'prompt' | 'write'>('prompt');
  const [planOpen, setPlanOpen] = useState(!a.text);
  const latest = useRef({ text, planText });
  latest.current = { text, planText };

  const save = (finish = false) =>
    update(() => {
      a.text = latest.current.text;
      a.plan = latest.current.planText;
      if (finish && !a.done) {
        a.done = true;
        a.end = Date.now();
      }
    });

  // Timer: once a second, count down and save what has been typed.
  useEffect(() => {
    const t = setInterval(() => {
      update(() => {
        if (a.done) return;
        a.text = latest.current.text;
        a.plan = latest.current.planText;
        a.remaining--;
        if (a.remaining <= 0) setTimeUp(true);
      });
    }, 1000);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const words = wordCount(text);
  const bg = THEMES[c?.theme ?? 0]?.[1] ?? '#fff';
  const low = a.remaining <= 300;

  return (
    <div className="player writer" style={{ ['--tbg' as string]: bg }}>
      <div className="wbar">
        <div className="l">
          {!hide && (
            <span className={`timer${low ? ' low' : ''}`} aria-live={low ? 'polite' : 'off'}>
              {mmss(a.remaining)}
            </span>
          )}
          <button className="pb" onClick={() => setHide(!hide)} aria-pressed={hide}>
            {hide ? 'Show time' : 'Hide time'}
          </button>
        </div>
        <b className="wtitle">Writing · Year {a.year}</b>
        <div className="r">
          <button
            className="pb"
            onClick={() => {
              save();
              router.push('/learn/writing');
            }}
          >
            Pause
          </button>
          <button className="pb on" onClick={() => setConfirm(true)}>
            Finish
          </button>
        </div>
      </div>
      <div className="wtabs" role="tablist">
        <button role="tab" aria-selected={tab === 'prompt'} onClick={() => setTab('prompt')}>
          Prompt
        </button>
        <button role="tab" aria-selected={tab === 'write'} onClick={() => setTab('write')}>
          Plan and write
        </button>
      </div>
      <div className="wmain" data-tab={tab}>
        <section className="wprompt" aria-label="Writing prompt">
          <PromptCard p={p} />
        </section>
        <section className="wedit" aria-label="Your writing">
          <details className="wplan" open={planOpen} onToggle={(e) => setPlanOpen(e.currentTarget.open)}>
            <summary>
              My plan <span className="note">(not marked)</span>
            </summary>
            <ul className="plan-tips">
              {plan.map(([h, tip]) => (
                <li key={h}>
                  <b>{h}:</b> {tip}
                </li>
              ))}
            </ul>
            <textarea
              value={planText}
              onChange={(e) => setPlanText(e.target.value)}
              rows={5}
              spellCheck={false}
              autoCorrect="off"
              autoCapitalize="off"
              placeholder="Jot down quick notes: words, ideas, the order of your paragraphs."
              aria-label="My plan"
            />
          </details>
          <label className="wlabel" htmlFor="wtext">
            My {p.genre === 'narrative' ? 'story' : 'persuasive writing'}
          </label>
          <textarea
            id="wtext"
            className="wtext"
            value={text}
            onChange={(e) => setText(e.target.value)}
            spellCheck={false}
            autoCorrect="off"
            autoCapitalize="off"
            autoComplete="off"
            placeholder="Start writing here. Leave an empty line between paragraphs."
          />
          <div className="wfoot note">
            <span>{words} words</span>
            <span>{low ? 'Less than 5 minutes left: check your spelling and punctuation.' : 'Press Enter twice to start a new paragraph.'}</span>
          </div>
        </section>
      </div>
      {confirm && (
        <Overlay>
          <h2>Finish writing?</h2>
          <p>
            You still have {Math.ceil(a.remaining / 60)} minutes. Good writers use spare time to read their work again and fix
            spelling, punctuation and paragraphs.
          </p>
          <div className="actions">
            <button className="fb" onClick={() => setConfirm(false)}>
              Keep writing
            </button>
            <button
              className="fb go"
              onClick={() => {
                save(true);
                setConfirm(false);
              }}
            >
              Finish
            </button>
          </div>
        </Overlay>
      )}
      {timeUp && (
        <Overlay>
          <h2>Time is up</h2>
          <p>Well done for writing for the whole time. Let&apos;s look at your writing.</p>
          <button className="fb go" onClick={() => save(true)}>
            See my feedback
          </button>
        </Overlay>
      )}
    </div>
  );
}
