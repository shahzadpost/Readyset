'use client';
import Link from 'next/link';
import { useRouter, usePathname } from 'next/navigation';
import { useApp } from './AppProvider';

export function Shell({ children }: { children: React.ReactNode }) {
  const { state, child, update, remote, saveError } = useApp();
  const canSettings = !remote || state.isAdmin;
  const router = useRouter();
  const path = usePathname();
  return (
    <>
      <header className="top">
        <div className="wrap">
          <Link className="logo" href="/" aria-label="ReadySet home">
            <i />
            ReadySet
          </Link>
          <nav className="kids" aria-label="Children">
            {state.children.map((k) => (
              <button
                key={k.id}
                className="kid"
                aria-pressed={k.id === state.current}
                onClick={() => {
                  update((s) => {
                    s.current = k.id;
                  });
                  router.push('/');
                }}
              >
                {k.name} · Y{k.year}
              </button>
            ))}
            <Link className="kid add" href="/add-child">
              + Add child
            </Link>
            {remote && (
              <Link className="kid" href="/account" aria-pressed={path === '/account'}>
                Account
              </Link>
            )}
            {canSettings && (
              <Link className="kid" href="/settings" aria-pressed={path === '/settings'}>
                Settings
              </Link>
            )}
          </nav>
        </div>
      </header>
      {child?.sample && (
        <div className="banner">
          <div className="wrap">
            Sam is a sample child with made-up results so you can look around. Add your own child to start fresh.
          </div>
        </div>
      )}
      {saveError && (
        <div className="banner" role="alert">
          <div className="wrap">{saveError}</div>
        </div>
      )}
      <main>{children}</main>
      <footer>
        <div className="wrap">
          ReadySet is NAPLAN-style practice made by an independent team. Our questions are our own. NAPLAN is run by
          ACARA and state and territory test authorities, who have not endorsed this site.{' '}
          {remote ? 'Your children and results are saved securely in Australia.' : 'Demo mode: data stays in this browser only.'}{' '}
          <Link href="/privacy">Privacy notice</Link>
        </div>
      </footer>
    </>
  );
}

export function Overlay({ children }: { children: React.ReactNode }) {
  return (
    <div className="overlay">
      <div className="dlg" role="dialog" aria-modal="true">
        {children}
      </div>
    </div>
  );
}
