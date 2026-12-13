import type { Question } from '@/lib/types';

// Pictures are SVG drawn at build time from each question's own numbers
// (content/numeracy/generator/diagrams.py). They are our own trusted content.
export function QuestionFigure({ q }: { q: Question }) {
  if (q.svg) return <figure className="fig" dangerouslySetInnerHTML={{ __html: q.svg }} />;
  if (q.dg) return <div className="dg">Picture: {q.dg}</div>;
  return null;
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
