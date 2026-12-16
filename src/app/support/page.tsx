import Link from 'next/link';
import { CONTACT_EMAIL } from '@/lib/config';

export const metadata = { title: 'Help and contact · ReadySet' };

const FAQ: [string, React.ReactNode][] = [
  [
    'I didn’t get the confirmation email',
    'Check your spam or promotions folder. On the sign-in page, type your email and password, press Sign in, then use “Send the confirmation email again”.',
  ],
  ['I forgot my password', 'On the sign-in page choose “Forgot your password?” and we’ll email you a link to set a new one.'],
  [
    'How do the tests work?',
    'Like the NAPLAN online test, each test has parts. After each part the next questions get harder or easier, depending on how your child went. Afterwards you see a score and which skills are strong or need work.',
  ],
  [
    'Is this an official NAPLAN result?',
    'No. ReadySet is independent practice with our own questions. Results are an estimate to guide practice, not an official NAPLAN result.',
  ],
  ['Can I move my child to another year?', 'Yes. On the home page tap another year. Results for each year stay saved.'],
  [
    'How do I delete our data?',
    <>
      Email us from the address you signed up with and we will delete your account and your children&apos;s results. See the{' '}
      <Link href="/privacy">privacy notice</Link> for details.
    </>,
  ],
];

export default function Support() {
  return (
    <>
      <header className="top">
        <div className="wrap">
          <Link className="logo" href="/">
            <i />
            ReadySet
          </Link>
        </div>
      </header>
      <main>
        <section className="wrap" style={{ paddingTop: 28, maxWidth: 760 }}>
          <h1>Help and contact</h1>
          <div className="card" style={{ margin: '16px 0 24px' }}>
            <h2 style={{ marginTop: 0 }}>Write to us</h2>
            <p>
              Questions, a problem with a question, or ideas: email{' '}
              <a href={`mailto:${CONTACT_EMAIL}?subject=ReadySet%20help`}>{CONTACT_EMAIL}</a>. We usually reply within two
              working days. Please don&apos;t include your child&apos;s full name.
            </p>
          </div>
          <h2>Common questions</h2>
          {FAQ.map(([q, a]) => (
            <details key={q} className="card fold" style={{ marginBottom: 12 }}>
              <summary>
                <h3 style={{ fontSize: 18 }}>{q}</h3>
              </summary>
              <p style={{ margin: 0 }}>{a}</p>
            </details>
          ))}
          <p style={{ marginTop: 24 }}>
            <Link href="/">← Back to ReadySet</Link> · <Link href="/try">Try the free sample test</Link>
          </p>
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
