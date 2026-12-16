import type { Passage, Question } from '@/lib/types';

// Pictures are SVG drawn at build time from each question's own numbers
// (content/numeracy/generator/diagrams.py). They are our own trusted content.
// Language conventions questions may also show a sentence in a box (q.ln).
export function QuestionFigure({ q }: { q: Question }) {
  return (
    <>
      {q.ln && q.fmt !== 'pick' && (
        <p className="ln">
          <Marked text={q.ln} />
        </p>
      )}
      {q.svg ? (
        <figure className="fig" dangerouslySetInnerHTML={{ __html: q.svg }} />
      ) : q.dg ? (
        <div className="dg">Picture: {q.dg}</div>
      ) : null}
    </>
  );
}

/** Text with **highlighted** words (shown in a highlight box, as NAPLAN shows the word to correct). */
export function Marked({ text }: { text: string }) {
  const bits = text.split(/\*\*(.+?)\*\*/g);
  return (
    <>
      {bits.map((b, i) =>
        i % 2 ? (
          <mark key={i} className="hl">
            {b}
          </mark>
        ) : (
          <span key={i}>{b}</span>
        ),
      )}
    </>
  );
}

/** A reading text: title, then paragraphs, subheadings ("## ") and dot points ("- "). */
export function PassageView({ p }: { p: Passage }) {
  return (
    <article className="passage" aria-label={`Reading text: ${p.title}`}>
      <p className="pkind">{p.kind}</p>
      <h2>{p.title}</h2>
      {p.body.split('\n\n').map((para, i) => {
        const lines = para.split('\n');
        if (lines.length === 1 && para.startsWith('## ')) return <h3 key={i}>{para.slice(3)}</h3>;
        if (lines.length === 1) return <p key={i}>{para}</p>;
        const out: React.ReactNode[] = [];
        let list: string[] = [];
        const flush = () => {
          if (list.length) out.push(<ul key={`u${out.length}`}>{list.map((x, k) => <li key={k}>{x}</li>)}</ul>);
          list = [];
        };
        lines.forEach((l, k) => {
          if (l.startsWith('- ')) return list.push(l.slice(2));
          flush();
          out.push(l.startsWith('## ') ? <h3 key={k}>{l.slice(3)}</h3> : <span key={k} className="pline">{l}</span>);
        });
        flush();
        return (
          <div key={i} className="pblock">
            {out}
          </div>
        );
      })}
    </article>
  );
}

export function speak(text: string, rate = 0.9) {
  try {
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'en-AU';
    u.rate = rate;
    speechSynthesis.speak(u);
  } catch {
    /* speech not available */
  }
}
