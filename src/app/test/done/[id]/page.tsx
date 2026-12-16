'use client';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useApp } from '@/components/AppProvider';
import { Celebrate } from '@/components/magic/Celebrate';
import { Shell } from '@/components/Shell';
import { isTest } from '@/lib/types';

export default function Done() {
  const { id } = useParams<{ id: string }>();
  const { state, child } = useApp();
  const a = state.attempts.find((x) => x.id === id);
  if (!a || !isTest(a)) return null;
  return (
    <Shell magic>
      <section className="sky done">
        <div className="wrap empty">
          <h1>Well done, {child?.name}!</h1>
          <p>You finished the {a.type === 'full' ? 'practice test' : 'quick check-up'}.</p>
          {state.settings.showScoreToChild && (
            <div className="big">
              {a.score}
              <small> out of {a.total}</small>
            </div>
          )}
          <Celebrate attemptId={a.id} />
          <div className="actions" style={{ justifyContent: 'center' }}>
            <Link className="btn yl" href={`/results/${a.id}`}>
              See results
            </Link>
          </div>
        </div>
      </section>
    </Shell>
  );
}
