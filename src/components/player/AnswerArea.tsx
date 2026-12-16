'use client';
import { useState } from 'react';
import { parts } from '@/lib/engine/scoring';
import type { Question } from '@/lib/types';
import { PickSentence } from '../PickSentence';

type Props = { q: Question; v?: string; onChange: (v: string) => void; locked?: boolean };

// Every answer type NAPLAN Online uses for numeracy: pick one, pick more than one,
// type a number, tick one box per table row, drag into order, and drag to match.
// Drag and drop also works by tapping a card, then tapping where it goes.
export function AnswerArea(p: Props) {
  switch (p.q.fmt) {
    case 'multi':
      return <Multi {...p} />;
    case 'grid':
      return <Grid {...p} />;
    case 'order':
      return <Slots {...p} kind="order" />;
    case 'match':
      return <Slots {...p} kind="match" />;
    case 'pick':
      return <PickSentence q={p.q} v={p.v} onChange={p.onChange} locked={p.locked} />;
    default:
      return p.q.o.length ? <Single {...p} /> : <Typed {...p} />;
  }
}

function Single({ q, v, onChange, locked }: Props) {
  const row = q.o.length <= 4 && q.o.every((o) => o[0].length <= 14);
  return (
    <div className={`opts${row ? ' row' : ''}`} role="radiogroup" aria-label="Answer choices">
      {q.o.map((o) => (
        <button key={o[0]} type="button" className="opt" role="radio" aria-checked={v === o[0]} disabled={locked} onClick={() => onChange(o[0])}>
          {o[0]}
        </button>
      ))}
    </div>
  );
}

function Multi({ q, v, onChange, locked }: Props) {
  const need = parts(q.a).length;
  const picked = parts(v).filter(Boolean);
  const toggle = (x: string) => {
    if (picked.includes(x)) onChange(picked.filter((y) => y !== x).join('|'));
    else if (picked.length < need) onChange([...picked, x].join('|'));
  };
  return (
    <div className="opts two" role="group" aria-label={`Choose ${need} answers`}>
      {q.o.map((o) => (
        <button key={o[0]} type="button" className="opt box" role="checkbox" aria-checked={picked.includes(o[0])} disabled={locked} onClick={() => toggle(o[0])}>
          {o[0]}
        </button>
      ))}
    </div>
  );
}

function Typed({ q, v, onChange, locked }: Props) {
  const word = q.fmt === 'text';
  return (
    <div className={`typed${word ? ' word' : ''}`}>
      <input
        id="typed"
        key={q.id}
        type="text"
        inputMode={word ? 'text' : 'decimal'}
        autoComplete="off"
        // spelling must be the child's own: no spell check or autocorrect
        spellCheck={false}
        autoCorrect="off"
        autoCapitalize="off"
        aria-label={word ? 'Type the word' : 'Type your answer'}
        disabled={locked}
        defaultValue={v || ''}
        onChange={(e) => onChange(e.target.value.trim())}
      />
    </div>
  );
}

function Grid({ q, v, onChange, locked }: Props) {
  const rows = q.rows || [],
    cols = q.cols || [];
  const cur = rows.map((_, i) => parts(v)[i] ?? '');
  const set = (r: number, c: number) => {
    const next = cur.slice();
    next[r] = next[r] === String(c) ? '' : String(c);
    onChange(next.join('|'));
  };
  return (
    <div className="scroll">
      <table className="tgrid">
        <thead>
          <tr>
            <th />
            {cols.map((c) => (
              <th key={c} scope="col">
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, ri) => (
            <tr key={r}>
              <th scope="row">{r}</th>
              {cols.map((c, ci) => (
                <td key={c}>
                  <button
                    type="button"
                    className="tick"
                    role="radio"
                    aria-checked={cur[ri] === String(ci)}
                    aria-label={`${r}: ${c}`}
                    disabled={locked}
                    onClick={() => set(ri, ci)}
                  />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Slots({ q, v, onChange, locked, kind }: Props & { kind: 'order' | 'match' }) {
  const n = kind === 'order' ? q.o.length : (q.rows || []).length;
  const filled = Array.from({ length: n }, (_, i) => parts(v)[i] ?? '');
  const pool = q.o.map((o) => o[0]).filter((x) => !filled.includes(x));
  const [held, setHeld] = useState<string | null>(null);

  const place = (slot: number, card: string) => {
    const next = filled.map((x) => (x === card ? '' : x));
    next[slot] = card;
    setHeld(null);
    onChange(next.join('|'));
  };
  const clear = (slot: number) => {
    const next = filled.slice();
    next[slot] = '';
    onChange(next.join('|'));
  };
  const card = (x: string, from: 'pool' | number) => (
    <button
      key={x}
      type="button"
      className="card-drag"
      draggable={!locked}
      aria-pressed={held === x}
      disabled={locked}
      onDragStart={(e) => {
        e.dataTransfer.setData('text/plain', x);
        setHeld(x);
      }}
      onClick={(e) => {
        e.stopPropagation();
        if (typeof from === 'number') clear(from);
        else setHeld(held === x ? null : x);
      }}
      aria-label={typeof from === 'number' ? `${x}. Tap to take it out` : `${x}. Tap, then tap a box to place it`}
    >
      {x}
    </button>
  );
  const slot = (i: number, label: string) => (
    <div
      key={i}
      className={`slot${held && !filled[i] ? ' ready' : ''}`}
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        const x = e.dataTransfer.getData('text/plain');
        if (x) place(i, x);
      }}
      onClick={() => held && !locked && place(i, held)}
      role="group"
      aria-label={label}
    >
      {kind === 'order' && <div className="slot-h">{label}</div>}
      <div className="slot-b">{filled[i] ? card(filled[i], i) : <span className="slot-empty">{held ? 'Tap to place' : ''}</span>}</div>
    </div>
  );

  return (
    <div className={`dnd ${kind}${q.o.some((o) => o[0].length > 24) ? ' long' : ''}`}>
      {kind === 'order' ? (
        <>
          <div className="pool" aria-label="Cards to place">
            {pool.map((x) => card(x, 'pool'))}
            {!pool.length && <span className="note">All placed. Tap a card to take it out.</span>}
          </div>
          <div className="slots" style={{ gridTemplateColumns: `repeat(${n}, minmax(0,1fr))` }}>
            {filled.map((_, i) => slot(i, q.slots?.[i] || `Box ${i + 1}`))}
          </div>
        </>
      ) : (
        <div className="match-wrap">
          <div className="match-rows">
            {(q.rows || []).map((r, i) => (
              <div key={r} className="match-row">
                <div className="match-l">{r}</div>
                {slot(i, `Match for ${r}`)}
              </div>
            ))}
          </div>
          <div className="pool col" aria-label="Cards to match">
            {pool.map((x) => card(x, 'pool'))}
          </div>
        </div>
      )}
    </div>
  );
}
