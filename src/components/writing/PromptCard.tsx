import type { WritingPrompt } from '@/lib/writing';

/** The prompt page: title, short stimulus, the task, ideas to use, and the Think about / Remember to lists. */
export function PromptCard({ p }: { p: WritingPrompt }) {
  return (
    <div className="pcard">
      <p className="note">{p.genre === 'narrative' ? 'Narrative (a story)' : 'Persuasive writing'}</p>
      <h1>{p.title}</h1>
      {p.lead.map((l) => (
        <p key={l}>{l}</p>
      ))}
      <p className="ptask">{p.task}</p>
      <div className="ideas">
        {Object.entries(p.ideas).map(([h, items]) => (
          <div key={h}>
            <b>{h}</b>
            <ul>
              {items.map((i) => (
                <li key={i}>{i}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>
      {p.genre === 'narrative' && <p className="note">You can use these ideas or make up your own.</p>}
      <div className="cols">
        <div>
          <b>Think about:</b>
          <ul>
            {p.think.map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
        </div>
        <div>
          <b>Remember to:</b>
          <ul>
            {p.remember.map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
