'use client';
import { useEffect, useState } from 'react';
import type { WritingBank } from '@/lib/writing';

let cache: Promise<WritingBank> | null = null;

/** Loads public/data/writing.json once. */
export function useWritingBank(): { bank: WritingBank | null; error: string } {
  const [bank, setBank] = useState<WritingBank | null>(null);
  const [error, setError] = useState('');
  useEffect(() => {
    cache ??= fetch('/data/writing.json').then((r) => {
      if (!r.ok) throw new Error('Could not load the writing prompts');
      return r.json();
    });
    cache.then(setBank).catch((e) => {
      cache = null;
      setError(e?.message || String(e));
    });
  }, []);
  return { bank, error };
}
