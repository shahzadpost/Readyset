'use client';
import { useRef, useState } from 'react';
import { evaluate, show } from '@/lib/calc';

// A floating ruler or protractor the child can drag and turn, like the on-screen tools in NAPLAN Online.
// Tap the tool's button in the top bar again to put it away.
export function FloatingTool({ kind, onClose }: { kind: 'ruler' | 'protractor'; onClose: () => void }) {
  const [pos, setPos] = useState({ x: 120, y: 220 });
  const [rot, setRot] = useState(0);
  const drag = useRef<{ dx: number; dy: number } | null>(null);
  const W = kind === 'ruler' ? 15 * 37.8 + 30 : 380;

  return (
    <div
      className="tool"
      style={{ left: pos.x, top: pos.y, transform: `rotate(${rot}deg)` }}
      onPointerDown={(e) => {
        if ((e.target as HTMLElement).closest('button')) return;
        (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
        drag.current = { dx: e.clientX - pos.x, dy: e.clientY - pos.y };
      }}
      onPointerMove={(e) => drag.current && setPos({ x: e.clientX - drag.current.dx, y: e.clientY - drag.current.dy })}
      onPointerUp={() => (drag.current = null)}
      role="dialog"
      aria-label={kind === 'ruler' ? 'Ruler. Drag to move.' : 'Protractor. Drag to move.'}
    >
      {kind === 'ruler' ? (
        <svg width={W} height="70" viewBox={`0 0 ${W} 70`}>
          <rect x="1" y="1" width={W - 2} height="68" rx="6" fill="rgba(253,241,200,.92)" stroke="#5a4a12" strokeWidth="2" />
          {Array.from({ length: 151 }, (_, i) => {
            const x = 15 + i * 3.78;
            const h = i % 10 === 0 ? 22 : i % 5 === 0 ? 15 : 9;
            return (
              <g key={i}>
                <line x1={x} y1="1" x2={x} y2={1 + h} stroke="#3a3008" strokeWidth={i % 10 ? 1 : 1.6} />
                {i % 10 === 0 && (
                  <text x={x} y="40" fontSize="13" textAnchor="middle" fill="#3a3008" fontFamily="Lexend, Arial">
                    {i / 10}
                  </text>
                )}
              </g>
            );
          })}
          <text x={W - 10} y="62" fontSize="12" textAnchor="end" fill="#3a3008" fontFamily="Lexend, Arial">
            cm
          </text>
        </svg>
      ) : (
        <svg width={W} height="200" viewBox="0 0 380 200">
          <path d="M10 190 A180 180 0 0 1 370 190 Z" fill="rgba(207,234,231,.9)" stroke="#0b5d5c" strokeWidth="2" />
          {Array.from({ length: 181 }, (_, d) => {
            const a = (Math.PI * d) / 180;
            const r1 = 178,
              r2 = d % 10 === 0 ? 160 : d % 5 === 0 ? 166 : 171;
            return (
              <line key={d} x1={190 - r1 * Math.cos(a)} y1={190 - r1 * Math.sin(a)} x2={190 - r2 * Math.cos(a)} y2={190 - r2 * Math.sin(a)} stroke="#0b3b3a" strokeWidth={d % 10 ? 0.8 : 1.4} />
            );
          })}
          {Array.from({ length: 19 }, (_, k) => {
            const d = k * 10,
              a = (Math.PI * d) / 180;
            return (
              <text key={d} x={190 - 146 * Math.cos(a)} y={194 - 146 * Math.sin(a)} fontSize="11" textAnchor="middle" fill="#0b3b3a" fontFamily="Lexend, Arial">
                {d}
              </text>
            );
          })}
          <line x1="190" y1="190" x2="190" y2="120" stroke="#0b3b3a" strokeWidth="1" />
          <circle cx="190" cy="190" r="4" fill="#0b3b3a" />
        </svg>
      )}
      <div className="tool-btns">
        <button type="button" onClick={() => setRot((r) => r - 15)} aria-label="Turn left">
          ↺
        </button>
        <button type="button" onClick={() => setRot((r) => r + 15)} aria-label="Turn right">
          ↻
        </button>
        <button type="button" onClick={onClose} aria-label="Put the tool away">
          ✕
        </button>
      </div>
    </div>
  );
}

const KEYS = ['C', '⌫', '(', ')', '7', '8', '9', '÷', '4', '5', '6', '×', '1', '2', '3', '-', '0', '.', '%', '+', 'x²', '√', 'π', '='];

// On-screen calculator for Years 7 and 9, opened from the top bar once the non-calculator part is over.
// It keeps its working when closed and opened again on the same question.
export function Calculator({ onClose }: { onClose: () => void }) {
  const [pos, setPos] = useState({ x: 0, y: 0 });
  const [expr, setExpr] = useState('');
  const [out, setOut] = useState('0');
  const [fresh, setFresh] = useState(false); // last key was =
  const drag = useRef<{ dx: number; dy: number } | null>(null);

  const press = (k: string) => {
    if (k === 'C') {
      setExpr('');
      setOut('0');
      setFresh(false);
      return;
    }
    if (k === '⌫') {
      setExpr((e) => (fresh ? '' : e.slice(0, -1)));
      setFresh(false);
      return;
    }
    if (k === '=') {
      const r = evaluate(expr);
      if (!expr) return;
      setOut(r.ok ? show(r.value) : 'Error');
      setFresh(true);
      return;
    }
    const t = k === 'x²' ? '²' : k;
    // after =, a number starts a new sum; an operator carries the answer on
    setExpr((e) => (!fresh ? e + t : /^[0-9.π√(]$/.test(t) || out === 'Error' ? t : out + t));
    setFresh(false);
  };

  return (
    <div
      className="tool calc"
      style={{ right: 24 - pos.x, top: 90 + pos.y }}
      role="dialog"
      aria-label="Calculator. Drag to move."
      tabIndex={-1}
      onKeyDown={(e) => {
        const map: Record<string, string> = { '*': '×', '/': '÷', Enter: '=', Backspace: '⌫', Escape: 'C', '^': 'x²' };
        const k = map[e.key] ?? e.key;
        if (KEYS.includes(k) || k === '²') {
          e.preventDefault();
          press(k);
        }
      }}
      onPointerDown={(e) => {
        if ((e.target as HTMLElement).closest('button')) return;
        (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
        drag.current = { dx: e.clientX - pos.x, dy: e.clientY - pos.y };
      }}
      onPointerMove={(e) => drag.current && setPos({ x: e.clientX - drag.current.dx, y: e.clientY - drag.current.dy })}
      onPointerUp={() => (drag.current = null)}
    >
      <div className="calc-top">
        <span>Calculator</span>
        <button type="button" onClick={onClose} aria-label="Close the calculator">
          ✕
        </button>
      </div>
      <div className="calc-screen" aria-live="polite">
        <div className="calc-expr">{expr ? expr + (fresh ? ' =' : '') : ' '}</div>
        <div className="calc-out">{fresh ? out : ' '}</div>
      </div>
      <div className="calc-keys">
        {KEYS.map((k) => (
          <button key={k} type="button" className={k === '=' ? 'eq' : /[÷×+\-]/.test(k) && k.length === 1 ? 'op' : ''} onClick={() => press(k)}>
            {k}
          </button>
        ))}
      </div>
    </div>
  );
}
