'use client';
import type { Question } from '@/lib/types';
import { pickLabel, pickWords } from '@/lib/pick';

// "Hot spot" answers, as NAPLAN Online uses for spelling and punctuation:
// the sentence is shown with a bubble under some words (pick the word, e.g. the
// spelling mistake or the word that needs a capital) or between words (pick the
// place where a missing comma, apostrophe or full stop goes).
// Option keys: "w3" = word 3, "g3" = the gap after word 3 (words counted from 0).

type Props = {
  q: Question;
  v?: string | null;
  onChange: (v: string) => void;
  locked?: boolean;
  /** After answering in practice: colour the right and wrong bubbles */
  reveal?: boolean;
};

export function PickSentence({ q, v, onChange, locked, reveal }: Props) {
  const words = pickWords(q);
  const keys = new Set(q.o.map((o) => o[0]));
  const cls = (k: string) =>
    `pk${v === k ? ' on' : ''}${reveal && k === q.a ? ' right' : ''}${reveal && v === k && k !== q.a ? ' wrong' : ''}`;
  const bubble = (k: string, label: string) => (
    <button
      type="button"
      className={cls(k)}
      role="radio"
      aria-checked={v === k}
      aria-label={label}
      disabled={locked}
      onClick={() => onChange(k)}
    />
  );
  return (
    <p className="ln pick" role="radiogroup" aria-label="Choose a place in the sentence">
      {words.map((w, i) => (
        <span key={i} className="pkw">
          <span className="pkword">
            {w}
            {keys.has(`w${i}`) && bubble(`w${i}`, `the word ${w}`)}
          </span>
          {keys.has(`g${i}`) ? <><span className="pkgap">{bubble(`g${i}`, pickLabel(q, `g${i}`))}</span><wbr /></> : ' '}
        </span>
      ))}
    </p>
  );
}
