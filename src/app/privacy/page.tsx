import Link from 'next/link';
import { PRIVACY_NOTICE_VERSION } from '@/lib/config';

export const metadata = { title: 'Privacy notice · ReadySet' };

// Plain-language privacy notice for parents and carers.
// DRAFT: to be checked by a privacy lawyer before public launch (Children's Online Privacy Code applies from 10 Dec 2027).
export default function Privacy() {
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
          <h1>Privacy notice</h1>
          <p className="note">Version {PRIVACY_NOTICE_VERSION} · Draft for our beta, written in plain words.</p>

          <h2>What we collect</h2>
          <p>
            <b>About you (the parent or carer):</b> your email address and a password. We never see your password; it is
            stored scrambled by our sign-in provider.
          </p>
          <p>
            <b>About your child:</b> a nickname, their school year, the colour theme they pick, and their answers to our
            questions. We do <b>not</b> ask for your child&apos;s surname, birthday, school, photo, location or contact
            details, and children never get their own email login.
          </p>

          <h2>Why we collect it</h2>
          <p>
            Only to run ReadySet: to show you your child&apos;s results, explain each answer, find the skills they need to
            practise, and choose practice questions. We record when you agreed to this notice for each child.
          </p>

          <h2>What we don&apos;t do</h2>
          <ul>
            <li>No advertising and no tracking pixels.</li>
            <li>We don&apos;t sell or share your child&apos;s information.</li>
            <li>We don&apos;t send your child&apos;s name or details to any AI service.</li>
            <li>
              If you ask for AI feedback, we send only what it needs (the year, the score, skill names, missed questions
              and the answers given, or the piece of writing) to Anthropic&apos;s Claude AI to write the feedback. No
              name, account or contact details go with it.
            </li>
          </ul>

          <h2>Where it is kept</h2>
          <p>
            In a secure database in Sydney, Australia, sent over encrypted connections. Each parent can only see their own
            children.
          </p>

          <h2>How long we keep it</h2>
          <p>
            Until you delete it. You can download or delete a child&apos;s data, or delete your whole account, at any time
            from the Account page. Deleting removes it from our live database straight away; backups clear on their
            normal cycle within 30 days.
          </p>

          <h2>Questions</h2>
          <p>
            Contact the ReadySet team if you have a question or a complaint about privacy. ReadySet is independent and is
            not connected to ACARA or NAPLAN.
          </p>
          <p style={{ marginTop: 24 }}>
            <Link href="/">← Back to ReadySet</Link>
          </p>
        </section>
      </main>
    </>
  );
}
