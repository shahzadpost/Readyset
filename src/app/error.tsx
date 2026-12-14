'use client';

// Friendly page for unexpected errors, showing the message so problems can be reported.
export default function ErrorPage({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <section className="wrap" style={{ padding: '40px 0', maxWidth: 640 }}>
      <h1>Something went wrong</h1>
      <p>Please try again. If it keeps happening, send us a screenshot of this page.</p>
      <p className="fbk no">{error.message || 'Unknown error'}</p>
      <div className="actions">
        <button className="btn yl" onClick={() => reset()}>
          Try again
        </button>
        <a className="btn alt" href="/">
          Home
        </a>
      </div>
    </section>
  );
}
