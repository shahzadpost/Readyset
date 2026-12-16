'use client';
import { useEffect, useState } from 'react';

/** Design options while Shahzad chooses one. Remove the bar (and unused looks) once a look is picked. */
export const LOOKS = [
  ['night', 'A · Starry night'],
  ['clay', 'B · Soft clay'],
  ['clean', 'C · Clean'],
  ['adventure', 'D · Adventure'],
] as const;
const KEY = 'readyset-look';

export function LookSwitcher() {
  const [look, setLook] = useState('night');
  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get('look');
    let v = q;
    try {
      v ??= localStorage.getItem(KEY);
    } catch {
      /* storage blocked */
    }
    if (v && LOOKS.some((l) => l[0] === v)) setLook(v);
  }, []);
  useEffect(() => {
    const el = document.documentElement;
    if (look === 'night') delete el.dataset.look;
    else el.dataset.look = look;
    try {
      localStorage.setItem(KEY, look);
    } catch {
      /* storage blocked */
    }
  }, [look]);
  return (
    <div className="lookbar" role="group" aria-label="Choose a design">
      <span>Design</span>
      {LOOKS.map(([id, name]) => (
        <button key={id} aria-pressed={look === id} onClick={() => setLook(id)} title={name}>
          {name.split(' · ')[0]}
        </button>
      ))}
    </div>
  );
}
