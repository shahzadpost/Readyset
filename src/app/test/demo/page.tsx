'use client';
import Link from 'next/link';
import { useEffect, useState } from 'react';
import { useApp } from '@/components/AppProvider';
import { PlayerView } from '@/components/player/PlayerView';
import { THEMES } from '@/lib/config';
import { DEMO_QUESTIONS, DEMO_SECTIONS } from '@/lib/demo';
import type { Answer } from '@/lib/types';

const byId = Object.fromEntries(DEMO_QUESTIONS.map((x) => [x.id, x]));

// "Try the buttons": the real test player with six practice questions, one of each answer type.
// Nothing is saved or scored.
export default function DemoTest() {
  const { child: c } = useApp();
  const [i, setI] = useState(0);
  const [max, setMax] = useState(0);
  const [loaded, setLoaded] = useState(1);
  const [answers, setAnswers] = useState<Record<string, Answer>>({});
  const [z, setZ] = useState(1);
  const [hide, setHide] = useState(false);
  const [remaining, setRemaining] = useState(10 * 60);
  const [done, setDone] = useState(false);
  const ids = DEMO_SECTIONS.slice(0, loaded).flat().map((x) => x.id);
  const qid = ids[i];

  useEffect(() => {
    setAnswers((a) => ({ ...a, [qid]: { ...a[qid], seen: 1 } }));
    setMax((m) => Math.max(m, i));
  }, [qid, i]);
  useEffect(() => {
    if (done) return;
    const t = setInterval(() => setRemaining((r) => Math.max(0, r - 1)), 1000);
    return () => clearInterval(t);
  }, [done]);

  if (done)
    return (
      <div className="startpage">
        <div className="startcard">
          <h1>That&apos;s how the test works</h1>
          <p>You tried every kind of question. In a real test your answers are saved and scored.</p>
          <Link className="bigbtn" href="/learn">
            Back to ReadySet
          </Link>
        </div>
      </div>
    );

  const section = i < DEMO_SECTIONS[0].length ? 0 : 1;
  return (
    <PlayerView
      ids={ids}
      total={DEMO_QUESTIONS.length}
      i={i}
      max={max}
      answers={answers}
      stageEnd={section === 0 ? DEMO_SECTIONS[0].length - 1 : DEMO_QUESTIONS.length - 1}
      section={section}
      sections={2}
      loadedSections={loaded}
      sectionQids={DEMO_SECTIONS[section].map((x) => x.id)}
      remaining={remaining}
      hideTime={hide}
      z={z}
      year={c?.year ?? 5}
      bg={THEMES[c?.theme || 0][1]}
      getQ={(id) => byId[id]}
      onGo={setI}
      onAnswer={(v) => setAnswers((a) => ({ ...a, [qid]: { ...a[qid], v } }))}
      onFlag={() => setAnswers((a) => ({ ...a, [qid]: { ...a[qid], f: !a[qid]?.f } }))}
      onZoom={setZ}
      onHideTime={setHide}
      onNextSection={() => {
        setLoaded(2);
        setI(3);
      }}
      onFinish={() => setDone(true)}
      onPause={() => history.back()}
    />
  );
}
