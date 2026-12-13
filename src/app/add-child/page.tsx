'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { Shell } from '@/components/Shell';
import { PRIVACY_NOTICE_VERSION } from '@/lib/config';
import type { YearLevel } from '@/lib/types';
import { uid } from '@/lib/util';

export default function AddChild() {
  const { state, update } = useApp();
  const router = useRouter();
  const [name, setName] = useState('');
  const [year, setYear] = useState<YearLevel>(3);
  const [consent, setConsent] = useState(false);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!consent) return;
    const id = uid();
    update((s) => {
      s.children.push({
        id,
        name: name.trim() || 'My child',
        year,
        consent: { at: Date.now(), notice: PRIVACY_NOTICE_VERSION },
      });
      s.current = id;
    });
    router.push('/');
  };

  return (
    <Shell>
      <section className="band">
        <div className="wrap">
          <h1>Add a child</h1>
          <p>We only need a nickname and school year. No surname, birthday or school.</p>
          <form className="form" onSubmit={submit}>
            <label>
              Nickname
              <br />
              <input type="text" required maxLength={20} autoComplete="off" value={name} onChange={(e) => setName(e.target.value)} />
            </label>
            <fieldset style={{ border: 0, padding: 0 }}>
              <legend>School year</legend>
              <div className="radios">
                {([3, 5] as const).map((y) => (
                  <label key={y}>
                    <input type="radio" name="yr" checked={year === y} onChange={() => setYear(y)} /> Year {y}
                  </label>
                ))}
              </div>
            </fieldset>
            <label className="check">
              <input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} />
              <span>
                I am this child&apos;s parent or carer and I agree to ReadySet storing their nickname, year and answers to
                show results and choose practice, as set out in the{' '}
                <Link href="/privacy" target="_blank">
                  privacy notice
                </Link>
                . I can download or delete this at any time.
              </span>
            </label>
            <div className="actions">
              <button className="btn yl" type="submit">
                Add child
              </button>
              {state.children.length > 0 && (
                <Link className="btn alt" href="/">
                  Cancel
                </Link>
              )}
            </div>
          </form>
        </div>
      </section>
    </Shell>
  );
}
