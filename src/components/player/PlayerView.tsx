'use client';
import { useEffect, useRef, useState } from 'react';
import { PassageView, QuestionFigure } from '@/components/QuestionFigure';
import { domainInfo } from '@/lib/config';
import { hasAnswer } from '@/lib/engine/scoring';
import type { Answer, Passage, Question } from '@/lib/types';
import { AnswerArea } from './AnswerArea';
import { Arrow, CalcIcon, FlagIcon, GridIcon, Lock, Play, ProtractorIcon, RulerIcon, Speaker, StopSign, Zoom } from './icons';
import { Calculator, FloatingTool } from './Tools';

export interface PlayerProps {
  ids: string[]; // questions loaded so far, in order
  total: number; // questions in the whole test
  i: number; // current question
  max: number; // furthest question reached
  answers: Record<string, Answer>;
  stageEnd: number; // index of the last question in the current section
  section: number; // current section, from 0
  sections: number; // sections in the test
  loadedSections: number;
  sectionQids: string[];
  remaining: number; // seconds
  hideTime: boolean;
  z: number;
  year: number;
  bg: string; // colour theme
  getQ: (id: string) => Question;
  /** Test area: decides what the play button reads and which tools show (default numeracy) */
  domain?: string;
  /** Reading texts, for questions with q.p */
  getPassage?: (id: string) => Passage | undefined;
  onGo: (i: number) => void;
  onAnswer: (v: string) => void;
  onFlag: () => void;
  onZoom: (z: number) => void;
  onHideTime: (hide: boolean) => void;
  onNextSection: () => void;
  onFinish: () => void;
  onPause?: () => void;
  /** Years 7 and 9: index of the last non-calculator question (none if undefined) */
  ncEnd?: number;
  /** the non-calculator part is closed: its questions are locked and the calculator is open */
  ncDone?: boolean;
  onCloseNc?: () => void;
}

type View = 'q' | 'summary' | 'final' | 'stop' | 'confirm' | 'ncstop';
type Filter = 'all' | 'ans' | 'un' | 'nr' | 'fl';
const ZOOMS = [1, 1.25, 1.5, 2, 3];

/** Splits a question into its lead-in sentences and the final question, so the picture sits between them. */
export function splitStem(t: string): [string[], string] {
  // no look-behind in the pattern: older iPad Safari can't run it
  const s = t
    .replace(/([.?!:])\s+(?=[A-Z0-9])/g, '$1\u0000')
    .split('\u0000')
    .filter(Boolean);
  if (s.length < 2) return [[], t];
  return [s.slice(0, -1), s[s.length - 1]];
}

// The test player. Its layout follows NAPLAN Online so children know the buttons on test day:
// zoom and timer top left, "Question x of y" with the question grid top centre, tools top right,
// an audio bar underneath, Back bottom left, Flag and Next bottom right.
export function PlayerView(p: PlayerProps) {
  const [view, setView] = useState<View>('q');
  const [filter, setFilter] = useState<Filter>('all');
  const [tool, setTool] = useState<'ruler' | 'protractor' | null>(null);
  const [calcOn, setCalcOn] = useState(false);
  const [muted, setMuted] = useState(false);
  const [audio, setAudio] = useState({ playing: false, t: 0, dur: 0 });
  const mainRef = useRef<HTMLDivElement>(null);
  const qid = p.ids[p.i];
  const q = p.getQ(qid);
  const ans = p.answers[qid] || {};

  const info = domainInfo(p.domain ?? 'numeracy');
  // Numeracy reads the question; spelling questions read the word; reading tests have no sound.
  const speech = info.audio === 'all' ? q.t : info.audio === 'say' ? q.say || '' : '';
  const passage = q.p ? p.getPassage?.(q.p) : undefined;
  const words = (speech.match(/\S+/g) || []).length;
  const dur = Math.max(4, Math.round(words / 2.4));

  // Stop any reading and reset the audio bar when the question changes.
  useEffect(() => {
    stopSpeech();
    setAudio({ playing: false, t: 0, dur });
    mainRef.current?.focus();
    mainRef.current?.scrollTo(0, 0);
  }, [qid, dur]);

  useEffect(() => {
    if (!audio.playing) return;
    const t = setInterval(() => setAudio((a) => (a.t + 1 >= a.dur ? { ...a, t: a.dur } : { ...a, t: a.t + 1 })), 1000);
    return () => clearInterval(t);
  }, [audio.playing]);

  const play = () => {
    if (audio.playing) {
      stopSpeech();
      return setAudio((a) => ({ ...a, playing: false }));
    }
    setAudio({ playing: true, t: 0, dur });
    readAloud(speech, muted, () => setAudio((a) => ({ ...a, playing: false, t: a.dur })));
  };

  const ncPart = p.ncEnd !== undefined && p.ncEnd >= 0;
  const locked = (k: number) => ncPart && !!p.ncDone && k <= p.ncEnd!;
  const inNc = ncPart && !p.ncDone && p.i <= p.ncEnd!;
  const calculator = ncPart && !!p.ncDone;

  const next = () => {
    if (inNc && p.i === p.ncEnd) return setView('ncstop');
    if (p.i < p.stageEnd || p.section < p.loadedSections - 1) return p.onGo(p.i + 1);
    if (p.loadedSections < p.sections) setView('stop');
    else {
      setFilter('all');
      setView('final');
    }
  };

  const hours = Math.floor(Math.max(0, p.remaining) / 3600);
  const mins = Math.floor((Math.max(0, p.remaining) % 3600) / 60);
  const secs = Math.max(0, p.remaining) % 60;
  const hidden = p.hideTime && p.remaining > 600;
  const tools = p.year >= 5 && info.tools;
  const onSummary = view === 'summary' || view === 'final';

  const counts = {
    ans: p.ids.filter((x) => hasAnswer(p.answers[x]?.v)).length,
    un: p.ids.filter((x) => p.answers[x]?.seen && !hasAnswer(p.answers[x]?.v)).length,
    nr: p.total - p.ids.filter((x) => p.answers[x]?.seen).length,
    fl: p.ids.filter((x) => p.answers[x]?.f).length,
  };
  const ncUn = ncPart ? p.ids.slice(0, p.ncEnd! + 1).filter((x) => !hasAnswer(p.answers[x]?.v)).length : 0;
  const secUn = p.sectionQids.filter((x) => !hasAnswer(p.answers[x]?.v)).length;
  const [lead, ask] = splitStem(q.t);

  return (
    <div className="player">
      <div className="bar tbar" role="toolbar" aria-label="Test controls">
        <div className="bl">
          <button className="ib" aria-label={`Zoom, now ${Math.round(p.z * 100)} per cent`} onClick={() => p.onZoom(ZOOMS[(ZOOMS.indexOf(p.z) + 1) % ZOOMS.length])}>
            <Zoom size={34} />
            {p.z > 1 && <small>{Math.round(p.z * 100)}%</small>}
          </button>
          {p.z > 1 && (
            <button className="pill" onClick={() => p.onZoom(1)}>
              Fit
            </button>
          )}
          <div className="clock" aria-live="off">
            {hidden ? (
              <span className="clock-hid">Time hidden</span>
            ) : (
              <>
                <span className="clock-n">
                  {p.remaining < 600 ? `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}` : `${String(hours).padStart(2, '0')}:${String(mins).padStart(2, '0')}`}
                </span>
                <span className="clock-l">{p.remaining < 600 ? 'Mins Secs' : 'Hours Mins'}</span>
              </>
            )}
          </div>
          <button className="pill round" onClick={() => p.onHideTime(!hidden)} disabled={p.remaining <= 600}>
            {hidden ? 'Show time' : 'Hide time'}
          </button>
        </div>
        <div className="bc">
          <button
            className="qno"
            onClick={() => {
              setFilter('all');
              setView(onSummary ? 'q' : 'summary');
            }}
            aria-label={`Question ${p.i + 1} of ${p.total}. Show all questions`}
          >
            <span className="qword">Question</span> <b>{p.i + 1}</b> <span>of</span> <b>{p.total}</b>
            <GridIcon size={30} />
          </button>
        </div>
        <div className="br">
          <button className="ib" aria-pressed={muted} aria-label={muted ? 'Sound off. Turn sound on' : 'Sound on. Turn sound off'} onClick={() => setMuted((m) => !m)}>
            <Speaker size={32} muted={muted} />
          </button>
          {calculator && (
            <button className="ib" aria-pressed={calcOn} aria-label="Calculator" onClick={() => setCalcOn((c) => !c)}>
              <CalcIcon size={30} />
            </button>
          )}
          {tools && (
            <>
              <button className="ib" aria-pressed={tool === 'ruler'} aria-label="Ruler" onClick={() => setTool((t) => (t === 'ruler' ? null : 'ruler'))}>
                <RulerIcon size={30} />
              </button>
              <button className="ib" aria-pressed={tool === 'protractor'} aria-label="Protractor" onClick={() => setTool((t) => (t === 'protractor' ? null : 'protractor'))}>
                <ProtractorIcon size={30} />
              </button>
            </>
          )}
        </div>
      </div>

      {view === 'q' && speech && (
        <div className="abar">
          <button className="ib" onClick={play} aria-label={audio.playing ? 'Stop' : info.audio === 'say' ? 'Hear the word' : 'Read the question to me'}>
            <Play size={26} playing={audio.playing} />
          </button>
          <Speaker size={26} muted={muted} />
          <div className="track" aria-hidden="true">
            <div style={{ width: `${(100 * audio.t) / (audio.dur || 1)}%` }} />
          </div>
          <span className="atime">
            {fmt(audio.t)} / {fmt(audio.dur)}
          </span>
        </div>
      )}

      <div className="pmain" id="qmain" tabIndex={-1} ref={mainRef} style={{ ['--tbg' as string]: p.bg }}>
        {view === 'q' && passage && (
          <div className="qsplit" style={{ ['--z' as string]: p.z }}>
            <div className="qsplit-text" key={passage.id}>
              <PassageView p={passage} />
            </div>
            <div className="qsplit-q qwrap">
              {lead.map((l, k) => (
                <p className="qt" key={k}>
                  {l}
                </p>
              ))}
              <QuestionFigure q={q} />
              <p className="qt ask">{ask}</p>
              <AnswerArea q={q} v={ans.v} onChange={p.onAnswer} />
            </div>
          </div>
        )}

        {view === 'q' && !passage && (
          <div className="qwrap" style={{ ['--z' as string]: p.z }}>
            {speech && (
              <button className="say-ic" onClick={play} aria-label={info.audio === 'say' ? 'Hear the word' : 'Read the question to me'}>
                <Speaker size={24} />
              </button>
            )}
            {lead.map((l, k) => (
              <p className="qt" key={k}>
                {l}
              </p>
            ))}
            {inNc && p.i === 0 && <p className="ncnote">Questions 1 to {p.ncEnd! + 1}: no calculator.</p>}
            <QuestionFigure q={q} />
            <p className="qt ask">{ask}</p>
            <AnswerArea q={q} v={ans.v} onChange={p.onAnswer} />
          </div>
        )}

        {onSummary && (
          <div className="summary">
            <div className="notch" />
            <h2>{view === 'final' ? 'Check your answers' : 'Progress summary'}</h2>
            <div className="ftabs" role="tablist">
              {(
                [
                  ['all', 'Show all', null],
                  ['ans', 'Answered', counts.ans],
                  ['un', 'Not answered', counts.un],
                  ['nr', 'Not read', counts.nr],
                  ['fl', 'Flagged', counts.fl],
                ] as [Filter, string, number | null][]
              ).map(([f, l, n]) => (
                <button key={f} role="tab" aria-selected={filter === f} onClick={() => setFilter(f)}>
                  <span className={`fbadge ${f}`}>{n ?? ''}</span>
                  {l}
                </button>
              ))}
            </div>
            <h3>Questions</h3>
            <p>Click a number to go to that question.</p>
            <div className="tiles">
              {Array.from({ length: p.total }, (_, k) => {
                const x = p.ids[k];
                const r = (x && p.answers[x]) || {};
                const st = hasAnswer(r.v) ? 'ans' : r.seen ? 'un' : 'nr';
                const show = filter === 'all' || (filter === 'fl' ? !!r.f : filter === st);
                if (!show) return null;
                return (
                  <button
                    key={k}
                    className={`tile ${st}${r.f ? ' fl' : ''}${k === p.i ? ' cur' : ''}`}
                    disabled={!x || k > p.max || locked(k)}
                    aria-label={`Question ${k + 1}, ${st === 'ans' ? 'answered' : st === 'un' ? 'not answered' : 'not read'}${r.f ? ', flagged' : ''}`}
                    onClick={() => {
                      p.onGo(k);
                      setView('q');
                    }}
                  >
                    {k + 1}
                  </button>
                );
              })}
            </div>
            {view === 'final' && <p className="note">When you have checked your answers, press Finish.</p>}
          </div>
        )}

        {view === 'stop' && (
          <div className="stopcard" role="alertdialog" aria-labelledby="stop-h">
            <Lock />
            <h2 id="stop-h">You have finished section {p.section + 1} of the test.</h2>
            <p className="big-line">
              You have <b>{secUn}</b> unanswered question{secUn === 1 ? '' : 's'} in this section.
            </p>
            <StopSign />
            <p>
              After you click <b>Yes, I want to start the next section</b>, your answers in this section will be scored and
              the next section will be chosen for you. You can still come back to check this section before you finish.
            </p>
            <p>
              <b>Are you ready to start the next section?</b>
            </p>
            <button className="wide" onClick={() => setView('q')}>
              No, I want to check my answers.
            </button>
            <button
              className="wide"
              onClick={() => {
                setView('q');
                p.onNextSection();
              }}
            >
              Yes, I want to start the next section.
            </button>
          </div>
        )}

        {view === 'ncstop' && (
          <div className="stopcard" role="alertdialog" aria-labelledby="nc-h">
            <Lock />
            <h2 id="nc-h">You have finished the non-calculator questions.</h2>
            <p className="big-line">
              You have <b>{ncUn}</b> unanswered question{ncUn === 1 ? '' : 's'} in this part.
            </p>
            <StopSign />
            <p>
              After you click <b>Yes, I want to continue</b>, you <b>cannot come back</b> to questions 1 to {p.ncEnd! + 1}. The
              calculator will then be available in the top bar.
            </p>
            <p>
              <b>Are you ready to go on?</b>
            </p>
            <button className="wide" onClick={() => setView('q')}>
              No, I want to check my answers.
            </button>
            <button
              className="wide"
              onClick={() => {
                setView('q');
                p.onCloseNc?.();
                p.onGo(p.ncEnd! + 1);
              }}
            >
              Yes, I want to continue.
            </button>
          </div>
        )}

        {view === 'confirm' && (
          <div className="stopcard" role="alertdialog" aria-labelledby="fin-h">
            <h2 id="fin-h">Have you finished checking your questions and answers?</h2>
            <p>
              You have <b>{counts.un + Math.max(0, p.total - p.ids.length)}</b> unanswered and <b>{counts.fl}</b> flagged
              questions.
            </p>
            <button className="wide" onClick={() => setView('final')}>
              No, I want to keep checking.
            </button>
            <button className="wide" onClick={p.onFinish}>
              Yes, I have finished the test.
            </button>
          </div>
        )}
      </div>

      {(view === 'q' || onSummary) && (
        <div className="foot tfoot">
          <div className="fl">
            {((view === 'q' && p.i > 0 && !locked(p.i - 1)) || onSummary) && (
              <button className="nav" onClick={() => (onSummary ? setView('q') : p.onGo(p.i - 1))}>
                <Arrow left size={28} /> Back
              </button>
            )}
          </div>
          <div className="fm">
            {p.onPause && (
              <button className="pause" onClick={p.onPause}>
                Pause
              </button>
            )}
          </div>
          {view === 'q' && (
            <button className="flagb" aria-pressed={!!ans.f} onClick={p.onFlag}>
              {ans.f ? 'Flagged' : 'Flag'} <FlagIcon size={34} on={!!ans.f} />
            </button>
          )}
          <button
            className="nav"
            onClick={() => {
              if (view === 'final') return setView('confirm');
              if (view === 'summary') return setView('q');
              next();
            }}
          >
            {view === 'final' ? 'Finish' : 'Next'} <Arrow size={28} />
          </button>
        </div>
      )}

      {tool && <FloatingTool kind={tool} onClose={() => setTool(null)} />}
      {calculator && calcOn && <Calculator onClose={() => setCalcOn(false)} />}
    </div>
  );
}

const fmt = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

function stopSpeech() {
  try {
    speechSynthesis.cancel();
  } catch {
    /* no speech */
  }
}

function readAloud(text: string, muted: boolean, done: () => void) {
  try {
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'en-AU';
    u.rate = 0.9;
    u.volume = muted ? 0 : 1;
    u.onend = done;
    speechSynthesis.speak(u);
  } catch {
    done();
  }
}
