'use client';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { PlayerView } from '@/components/player/PlayerView';
import { Overlay } from '@/components/Shell';
import { THEMES } from '@/lib/config';
import { advanceStage, finishTest, order, stageOf } from '@/lib/engine/adaptive';
import { isTest, type TestAttempt } from '@/lib/types';

// A real practice test: the adaptive engine and saved answers around the shared test player.
export default function Player() {
  const { id } = useParams<{ id: string }>();
  const { state, bankOf, q, child: c, update } = useApp();
  const router = useRouter();
  const [timeUp, setTimeUp] = useState(false);
  const found = state.attempts.find((x) => x.id === id);
  const a = found && isTest(found) ? (found as TestAttempt) : null;
  const finished = !!a?.done;
  // every test is scored with its own domain's questions
  const bank = bankOf(a?.domain ?? 'numeracy');

  useEffect(() => {
    if (!a || !c) router.replace('/');
    else if (finished && !timeUp) router.replace(`/test/done/${id}`);
  }, [a, c, finished, timeUp, id, router]);

  // Timer: counts down once a second; when time runs out, the test is submitted.
  const running = !!a && !a.done && !timeUp;
  useEffect(() => {
    if (!running) return;
    const t = setInterval(() => {
      update((s) => {
        const x = s.attempts.find((y) => y.id === id) as TestAttempt | undefined;
        if (!x || x.done) return;
        x.remaining--;
        if (x.remaining <= 0) {
          while (x.stages.length < 3) advanceStage(bank, s.settings, s.attempts, x);
          finishTest(bank, x);
          setTimeUp(true);
        }
      });
    }, 1000);
    return () => clearInterval(t);
  }, [running, id, bank, update]);

  // Mark the current question as read.
  const ids = a ? order(a) : [];
  const qid = a ? ids[a.i] : '';
  useEffect(() => {
    if (!a || !qid) return;
    if (!a.answers[qid]?.seen || a.max < a.i)
      update(() => {
        a.answers[qid] = { ...a.answers[qid], seen: 1 };
        a.max = Math.max(a.max, a.i);
      });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [qid]);

  if (timeUp)
    return (
      <Overlay>
        <h2>Time is up</h2>
        <p>Your answers have been saved and sent.</p>
        <button className="fb go" onClick={() => router.push(`/test/done/${id}`)}>
          OK
        </button>
      </Overlay>
    );
  if (!a || !c || a.done) return null;

  const s = stageOf(a, a.i);
  // Years 7 and 9: the first questions of the test are the non-calculator part
  let nc = 0;
  while (nc < a.stages[0].qids.length && q(a.stages[0].qids[nc])?.nc) nc++;
  return (
    <PlayerView
      ids={ids}
      total={a.total}
      i={a.i}
      max={a.max}
      answers={a.answers}
      stageEnd={a.stages.slice(0, s + 1).reduce((n, x) => n + x.qids.length, 0) - 1}
      section={s}
      sections={3}
      loadedSections={a.stages.length}
      sectionQids={a.stages[s].qids}
      remaining={a.remaining}
      hideTime={!!a.hideTime}
      z={a.z || 1}
      year={c.year}
      bg={THEMES[c.theme || 0][1]}
      getQ={q}
      domain={a.domain}
      getPassage={(pid) => bank.passages?.[pid]}
      onGo={(i) => update(() => void (a.i = i))}
      onAnswer={(v) => update(() => void (a.answers[qid] = { ...a.answers[qid], v }))}
      onFlag={() => update(() => void (a.answers[qid] = { ...a.answers[qid], f: !a.answers[qid]?.f }))}
      onZoom={(z) => update(() => void (a.z = z))}
      onHideTime={(h) => update(() => void (a.hideTime = h))}
      onNextSection={() =>
        update((st) => {
          advanceStage(bank, st.settings, st.attempts, a);
          a.i++;
        })
      }
      // the effect above opens the "Well done" page once the test is marked done
      onFinish={() => update(() => finishTest(bank, a))}
      onPause={() => router.push(`/learn/${a.domain}`)}
      ncEnd={nc ? nc - 1 : undefined}
      ncDone={!!a.ncDone}
      onCloseNc={() => update(() => void (a.ncDone = true))}
    />
  );
}
