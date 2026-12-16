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
  const [mode, setMode] = useState<Mode>('signin');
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
      <main>
        <section className="band">
          <div className="wrap" style={{ maxWidth: 560 }}>
            <h1>{titles[mode]}</h1>
            {mode === 'signin' && <p>NAPLAN-style practice for Years 3, 5, 7 and 9: Numeracy, Language conventions and Reading. Parents sign in here.</p>}
            {mode === 'signup' && (
              <p>
                Accounts are for parents and carers. Children don&apos;t need an email: you add them inside your account
                with just a nickname and school year.
              </p>
            )}
            <form className="form card" onSubmit={submit}>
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
        </section>
      </main>
      <footer>
        <div className="wrap">
          ReadySet is NAPLAN-style practice made by an independent team. NAPLAN is run by ACARA and state and territory test
          authorities, who have not endorsed this site. <Link href="/privacy">Privacy notice</Link>
        </div>
      </footer>
    </>
  );
}

function friendly(m: string) {
  if (/invalid login credentials/i.test(m)) return 'That email and password don’t match. Please try again.';
  if (/email not confirmed/i.test(m)) return 'Please confirm your email first. Check your inbox for our link.';
  if (/already registered/i.test(m)) return 'There is already an account with this email. Try signing in.';
  if (/rate limit/i.test(m)) return 'Too many tries. Please wait a few minutes and try again.';
  return m;
}
