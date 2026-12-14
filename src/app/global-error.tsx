'use client';
import './globals.css';

// Shown if the whole app fails to start, so the person sees the reason instead of a blank page.
export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <html lang="en-AU">
      <body>
        <section className="wrap" style={{ padding: '40px 0', maxWidth: 640 }}>
          <h1>Something went wrong</h1>
          <p>Please try again. If it keeps happening, send us a screenshot of this page.</p>
          <p className="fbk no">{error.message || 'Unknown error'}</p>
          <button className="btn yl" onClick={() => reset()}>
            Try again
          </button>
        </section>
      </body>
    </html>
  );
}
