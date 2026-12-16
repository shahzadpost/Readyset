'use client';
import Link from 'next/link';
import type { User } from '@supabase/supabase-js';
import { useEffect, useState } from 'react';
import { PRIVACY_NOTICE_VERSION } from '@/lib/config';
import { supabase, supabaseConfigProblem } from '@/lib/store/supabase';

type Mode = 'signin' | 'signup' | 'forgot' | 'recovery';

/** Shows the parent sign-in screens until someone is signed in, then renders the app for that parent. */
export function AuthGate({ children }: { children: (user: User) => React.ReactNode }) {
  const problem = supabaseConfigProblem();
  if (problem) return <SetupProblem problem={problem} />;
  return <AuthGateInner>{children}</AuthGateInner>;
}

function SetupProblem({ problem }: { problem: string }) {
  return (
    <section className="wrap" style={{ padding: '40px 0', maxWidth: 640 }}>
      <h1>ReadySet isn&apos;t connected yet</h1>
      <p>The site can&apos;t reach its database because of a setting in Vercel:</p>
      <p className="fbk no">{problem}</p>
      <p>
        In Vercel, open the project, then Settings, then Environment Variables. Fix the value (copy it again from
        Supabase), save, then redeploy.
      </p>
    </section>
  );
}

/** Reads an error Supabase put in the address after an email link, e.g. #error_code=otp_expired */
function linkErrorFromUrl(): string {
  if (typeof window === 'undefined') return '';
  const p = new URLSearchParams(window.location.hash.slice(1) || window.location.search.slice(1));
  const code = p.get('error_code') || p.get('error');
  if (!code) return '';
  // Tidy the address so a reload doesn't show the message again.
  history.replaceState(null, '', window.location.pathname);
  if (code === 'otp_expired')
    return 'That email link has expired or was already used. If you already confirmed your email, just sign in below. Otherwise, use "Send the confirmation email again".';
  return p.get('error_description')?.replace(/\+/g, ' ') || 'That email link did not work. Please try again.';
}

function AuthGateInner({ children }: { children: (user: User) => React.ReactNode }) {
  const [user, setUser] = useState<User | null | undefined>(undefined);
  const [mode, setMode] = useState<Mode>(() =>
    typeof window !== 'undefined' && new URLSearchParams(window.location.search).has('signup') ? 'signup' : 'signin',
  );
  const [linkError] = useState(linkErrorFromUrl);

  useEffect(() => {
    const sb = supabase();
    sb.auth.getSession().then(({ data }) => setUser(data.session?.user ?? null));
    const { data } = sb.auth.onAuthStateChange((event, session) => {
      if (event === 'PASSWORD_RECOVERY') setMode('recovery');
      setUser(session?.user ?? null);
    });
    return () => data.subscription.unsubscribe();
  }, []);

  if (user === undefined) return <p className="loading">Loading ReadySet…</p>;
  if (user && mode !== 'recovery') return <>{children(user)}</>;
  return <AuthScreen mode={mode} setMode={setMode} linkError={linkError} />;
}

function AuthScreen({ mode, setMode, linkError }: { mode: Mode; setMode: (m: Mode) => void; linkError: string }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [agree, setAgree] = useState(false);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState(linkError);
  const [showResend, setShowResend] = useState(!!linkError);
  const [busy, setBusy] = useState(false);

  const run = async (fn: () => Promise<void>) => {
    setBusy(true);
    setErr('');
    setMsg('');
    try {
      await fn();
    } catch (e) {
      setErr(e instanceof Error ? friendly(e.message) : 'Something went wrong. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  const resend = () =>
    run(async () => {
      if (!email) throw new Error('Type your email address above first.');
      const { error } = await supabase().auth.resend({
        type: 'signup',
        email,
        options: { emailRedirectTo: window.location.origin },
      });
      if (error) throw error;
      setMsg(`We've sent a new confirmation email to ${email}. Click the link in it once.`);
    });

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const sb = supabase();
    const origin = window.location.origin;
    if (mode === 'signin')
      run(async () => {
        const { error } = await sb.auth.signInWithPassword({ email, password });
        if (error) {
          if (/email not confirmed/i.test(error.message)) setShowResend(true);
          throw error;
        }
      });
    if (mode === 'signup')
      run(async () => {
        if (!agree) throw new Error('Please tick the box to agree to the privacy notice.');
        const { data, error } = await sb.auth.signUp({
          email,
          password,
          options: {
            emailRedirectTo: origin,
            data: { notice_version: PRIVACY_NOTICE_VERSION, agreed_at: new Date().toISOString() },
          },
        });
        if (error) throw error;
        if (!data.session)
          setMsg(`We've sent an email to ${email}. Click the link in it to confirm your address, then sign in.`);
      });
    if (mode === 'forgot')
      run(async () => {
        const { error } = await sb.auth.resetPasswordForEmail(email, { redirectTo: origin });
        if (error) throw error;
        setMsg(`If ${email} has an account, we've sent a link to set a new password.`);
      });
    if (mode === 'recovery')
      run(async () => {
        const { error } = await sb.auth.updateUser({ password });
        if (error) throw error;
        setMode('signin');
      });
  };

  const titles: Record<Mode, string> = {
    signin: 'Sign in',
    signup: 'Create a parent account',
    forgot: 'Forgot your password?',
    recovery: 'Choose a new password',
  };

  return (
    <>
      <header className="top">
        <div className="wrap">
          <span className="logo">
            <i />
            ReadySet
          </span>
        </div>
      </header>
      <main className="magic">
        <section className="sky authsky">
          <div className="wrap authgrid">
            <div className="pitch">
              <p className="eyebrow">NAPLAN-style practice · Years 3, 5, 7 and 9</p>
              <h1>Find the gaps. Fill them. Feel ready.</h1>
              <p className="lede">
                ReadySet&apos;s tests adapt to your child like the real NAPLAN online test, pinpoint the exact skills they
                find hard, then build each one up with targeted practice until it is strong.
              </p>
              <Link className="btn yl trybig" href="/try">
                Try a free test in all 4 areas
              </Link>
              <p className="note">No sign-up needed. About 25 minutes, with a full skills report.</p>
            </div>
            <div className="authbox">
              <h2>{titles[mode]}</h2>
              {mode === 'signup' && (
                <p>
                  Accounts are for parents and carers. Children don&apos;t need an email: you add them inside your
                  account with just a nickname and school year.
                </p>
              )}
            <form className="form" onSubmit={submit}>
              {mode !== 'recovery' && (
                <label>
                  Email
                  <br />
                  <input type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} style={{ width: '100%' }} />
                </label>
              )}
              {mode !== 'forgot' && (
                <label>
                  {mode === 'recovery' ? 'New password' : 'Password'}
                  <br />
                  <input
                    type="password"
                    required
                    minLength={8}
                    autoComplete={mode === 'signin' ? 'current-password' : 'new-password'}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    style={{ width: '100%' }}
                  />
                  {mode !== 'signin' && <span className="note">At least 8 characters.</span>}
                </label>
              )}
              {mode === 'signup' && (
                <label className="check">
                  <input type="checkbox" checked={agree} onChange={(e) => setAgree(e.target.checked)} />
                  <span>
                    I am a parent or carer, aged 18 or over, and I have read and agree to the{' '}
                    <Link href="/privacy" target="_blank">
                      privacy notice
                    </Link>
                    .
                  </span>
                </label>
              )}
              {err && (
                <p className="fbk no" role="alert" style={{ margin: 0 }}>
                  {err}
                </p>
              )}
              {msg && (
                <p className="fbk ok" role="status" style={{ margin: 0 }}>
                  {msg}
                </p>
              )}
              <div className="actions" style={{ marginTop: 0 }}>
                <button className="btn yl" type="submit" disabled={busy}>
                  {busy ? 'Please wait…' : mode === 'signup' ? 'Create account' : mode === 'forgot' ? 'Send reset link' : mode === 'recovery' ? 'Save new password' : 'Sign in'}
                </button>
                {showResend && mode === 'signin' && (
                  <button className="btn alt" type="button" disabled={busy} onClick={resend}>
                    Send the confirmation email again
                  </button>
                )}
              </div>
            </form>
            <p style={{ marginTop: 16 }}>
              {mode === 'signin' ? (
                <>
                  New here?{' '}
                  <button className="link" onClick={() => setMode('signup')}>
                    Create a parent account
                  </button>
                  <br />
                  <button className="link" onClick={() => setMode('forgot')}>
                    Forgot your password?
                  </button>
                </>
              ) : mode !== 'recovery' ? (
                <button className="link" onClick={() => setMode('signin')}>
                  ← Back to sign in
                </button>
              ) : null}
            </p>
            </div>
          </div>
        </section>
        <Features />
      </main>
      <footer>
        <div className="wrap">
          ReadySet is NAPLAN-style practice made by an independent team. NAPLAN is run by ACARA and state and territory test
          authorities, who have not endorsed this site. <Link href="/privacy">Privacy notice</Link> · <Link href="/support">Help and contact</Link>
        </div>
      </footer>
    </>
  );
}

const LOOP: [string, string][] = [
  ['Test that adapts', 'Questions get harder or easier as your child answers, so the test finds their real level quickly.'],
  ['Find each weak skill', 'Every question is tied to one curriculum skill. Results show which skills are strong and which need work, and why answers went wrong.'],
  ['Fix it with practice', 'Practice aims at the weakest skills first: easier questions first, hints when stuck, a worked answer every time.'],
  ['Check and celebrate', 'A quick re-check shows when a skill is fixed. Children earn stars and watch their skills turn green.'],
];

const FEATURES: [string, string, string][] = [
  ['adaptive', 'Adaptive tests, like the real thing', 'Questions get harder or easier as your child answers, the way the NAPLAN online test branches. Same screen, same buttons, same timer.'],
  ['target', 'Spots weak skills', 'Every question is linked to a curriculum skill, so after each test you see which skills are strong and which need work, not just a score.'],
  ['practice', 'Practice that targets the gaps', 'Short practice sets aim at the weakest skills first, with a hint when stuck and a worked answer after every question.'],
  ['star', 'Rewards that keep them going', 'Children earn stars, badges and a growing companion, with extra stars for turning a weak skill into a strong one.'],
  ['book', 'All four NAPLAN areas', 'Numeracy, Language conventions (spelling read aloud), Reading with original texts, and Writing with a self-check rubric.'],
  ['shield', 'Made for families', 'Children use a nickname, no email. Every question is our own, written for each year level.'],
];

function Features() {
  return (
    <section className="feats">
      <div className="wrap">
        <h2>How ReadySet works</h2>
        <ol className="loop">
          {LOOP.map(([h, p], n) => (
            <li key={h}>
              <span className="lnum">{n + 1}</span>
              <h3>{h}</h3>
              <p>{p}</p>
            </li>
          ))}
        </ol>
        <h2>Why parents choose it</h2>
        <div className="featgrid">
          {FEATURES.map(([icon, h, p]) => (
            <div key={icon} className={`feat f-${icon}`}>
              <span className="ficon" aria-hidden="true">
                <FeatureIcon name={icon} />
              </span>
              <h3>{h}</h3>
              <p>{p}</p>
            </div>
          ))}
        </div>
        <div className="featcta">
          <Link className="btn yl" href="/try">
            Try the free test
          </Link>
        </div>
      </div>
    </section>
  );
}

function FeatureIcon({ name }: { name: string }) {
  const s = { fill: 'none', stroke: 'currentColor', strokeWidth: 2.4, strokeLinecap: 'round', strokeLinejoin: 'round' } as const;
  return (
    <svg viewBox="0 0 24 24" width="28" height="28">
      {name === 'adaptive' && <path {...s} d="M4 18h4v-5h4V8h4V4h4M4 6l4 4" />}
      {name === 'target' && (
        <g {...s}>
          <circle cx="12" cy="12" r="8" />
          <circle cx="12" cy="12" r="4" />
          <circle cx="12" cy="12" r="0.6" />
        </g>
      )}
      {name === 'practice' && <path {...s} d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z" />}
      {name === 'star' && <path {...s} d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6L12 16.8 6.6 19.6l1.1-6-4.5-4.2 6.1-.8z" />}
      {name === 'book' && <path {...s} d="M4 5c3-1 6-1 8 1 2-2 5-2 8-1v14c-3-1-6-1-8 1-2-2-5-2-8-1zM12 6v14" />}
      {name === 'shield' && <path {...s} d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6zM9 12l2 2 4-4" />}
    </svg>
  );
}

function friendly(m: string) {
  if (/invalid login credentials/i.test(m)) return 'That email and password don’t match. Please try again.';
  if (/email not confirmed/i.test(m)) return 'Please confirm your email first. Check your inbox for our link.';
  if (/already registered/i.test(m)) return 'There is already an account with this email. Try signing in.';
  if (/rate limit/i.test(m)) return 'Too many tries. Please wait a few minutes and try again.';
  return m;
}
