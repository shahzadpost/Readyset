'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { Overlay, Shell } from '@/components/Shell';
import { supabase } from '@/lib/store/supabase';
import type { Child } from '@/lib/types';
import { fmtDate } from '@/lib/util';

// Parent account: download a child's data, delete a child, sign out, delete the whole account.
export default function Account() {
  const { state, remote, email, update, signOut, flush } = useApp();
  const router = useRouter();
  const [delChild, setDelChild] = useState<Child | null>(null);
  const [delAll, setDelAll] = useState(false);
  const [err, setErr] = useState('');

  useEffect(() => {
    if (!remote) router.replace('/');
  }, [remote, router]);
  if (!remote) return null;

  const download = (c: Child) => {
    const data = {
      exported: new Date().toISOString(),
      child: c,
      attempts: state.attempts.filter((a) => a.childId === c.id),
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = `readyset-${c.name.replace(/[^a-z0-9]+/gi, '-').toLowerCase()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <Shell>
      <section className="wrap" style={{ paddingTop: 28, maxWidth: 820 }}>
        <h1>Your account</h1>
        <p>
          Signed in as <b>{email}</b>
        </p>
        <div className="actions" style={{ marginTop: 0 }}>
          <button className="btn alt" onClick={() => signOut()}>
            Sign out
          </button>
        </div>

        <h2 style={{ marginTop: 32 }}>Children</h2>
        {state.children.length === 0 && <p className="note">No children added yet.</p>}
        {state.children.map((c) => {
          const n = state.attempts.filter((a) => a.childId === c.id && a.done).length;
          return (
            <div className="sk" key={c.id}>
              <span>
                <b>{c.name}</b> · Year {c.year}
                <br />
                <span className="note">
                  {n} finished test{n === 1 ? '' : 's'} or practice set{n === 1 ? '' : 's'}
                  {c.consent ? ` · you gave consent on ${fmtDate(c.consent.at)}` : ''}
                </span>
              </span>
              <span style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                <button className="btn sm alt" onClick={() => download(c)}>
                  Download data
                </button>
                <button className="btn sm alt" onClick={() => setDelChild(c)}>
                  Delete
                </button>
              </span>
            </div>
          );
        })}
        <div className="actions">
          <Link className="btn" href="/add-child">
            + Add child
          </Link>
        </div>

        <h2 style={{ marginTop: 32 }}>Delete your account</h2>
        <p>
          This deletes your login, every child, every consent record and every result straight away. It can&apos;t be
          undone.
        </p>
        <button className="btn alt" onClick={() => setDelAll(true)}>
          Delete my account
        </button>
        {err && (
          <p className="fbk no" role="alert">
            {err}
          </p>
        )}
        <p className="note" style={{ marginTop: 24 }}>
          Read our <Link href="/privacy">privacy notice</Link> to see what we keep and why.
        </p>
      </section>

      {delChild && (
        <Overlay>
          <h2>Delete {delChild.name}?</h2>
          <p>This removes {delChild.name}&apos;s profile, consent record and all their results. It can&apos;t be undone.</p>
          <div className="actions">
            <button className="fb" onClick={() => setDelChild(null)}>
              Cancel
            </button>
            <button
              className="fb go"
              onClick={async () => {
                const id = delChild.id;
                update((s) => {
                  s.children = s.children.filter((k) => k.id !== id);
                  s.attempts = s.attempts.filter((a) => a.childId !== id);
                  if (s.current === id) s.current = s.children[0]?.id ?? null;
                });
                setDelChild(null);
                await flush();
              }}
            >
              Delete
            </button>
          </div>
        </Overlay>
      )}
      {delAll && (
        <Overlay>
          <h2>Delete your whole account?</h2>
          <p>Your login, children and results will be deleted straight away. This can&apos;t be undone.</p>
          <div className="actions">
            <button className="fb" onClick={() => setDelAll(false)}>
              Cancel
            </button>
            <button
              className="fb go"
              onClick={async () => {
                const { error } = await supabase().rpc('delete_my_account');
                if (error) {
                  setErr('Sorry, we could not delete your account. Please try again.');
                  setDelAll(false);
                  return;
                }
                await supabase().auth.signOut();
              }}
            >
              Delete everything
            </button>
          </div>
        </Overlay>
      )}
    </Shell>
  );
}
