import type { ResultsFeedback } from './resultsFeedback';
import type { WritingAttempt } from './writing';

// Shared types for ReadySet. Field names in Question match the question bank JSON
// (built from the spreadsheets and source files in content/), so keep them short.

export type DomainId = 'numeracy' | 'conventions' | 'reading' | 'writing';
export type YearLevel = 3 | 5 | 7 | 9;

/** [option text, "mistake if chosen" label] */
export type Option = [string, string];

export interface Question {
  id: string; // e.g. Y3-T-0001 (test) or Y3-Q-0001 (practice)
  y: YearLevel;
  sk: string; // skill id, e.g. Y3-N-04
  d: number; // difficulty 1-5
  /**
   * mc = pick one, typed = type a number, multi = pick more than one (answer "x|y"),
   * grid = one tick per table row (answer = column number per row, "0|2|1"),
   * order = drag cards into slots (answer = cards in order, "a|b|c"),
   * match = drag a right-hand card next to each left item (answer = card per row, "a|b|c"),
   * text = type a word (spelling, reading); compared without case or end punctuation,
   * pick = tap a word or a gap in the sentence q.ln (answer "w3" = word 3, "g3" = gap after word 3).
   */
  fmt: 'mc' | 'typed' | 'multi' | 'grid' | 'order' | 'match' | 'pick' | string;
  t: string; // question text
  dg: string; // picture description
  svg?: string; // drawn picture (built by content/numeracy/generator/diagrams.py)
  o: Option[]; // options (empty for typed answers)
  a: string; // correct answer
  tw: [string, string][]; // common wrong typed answers + mistake label
  ex: string; // worked explanation
  h: string; // hint
  pool: 'practice' | 'test';
  st: string; // review status
  th?: string; // thinking type
  rows?: string[]; // grid: row labels; match: left-hand items
  cols?: string[]; // grid: column headings
  slots?: string[]; // order: slot headings, e.g. Smallest ... Largest
  /** Years 7 and 9: part of the non-calculator section at the start of the test */
  nc?: boolean;
  /** Years 7 and 9: written for no calculator (nc), needs one (calc) or either (any) */
  calc?: 'nc' | 'calc' | 'any';
  /** Year 9 link item: the Year 7 skill this question type also appears under */
  link?: string;
  /** Reading: id of the passage the question is about (bank.passages) */
  p?: string;
  /** A sentence shown in a box under the question. **word** is highlighted, ___ is a gap. */
  ln?: string;
  /** Spelling: what the audio says (the word, a sentence using it, the word again) */
  say?: string;
}

export interface Passage {
  id: string;
  y: YearLevel;
  title: string;
  kind: string; // text type, e.g. Narrative
  /** Paragraphs split by a blank line. A line starting "## " is a subheading, "- " a dot point. */
  body: string;
}

export interface Skill {
  name: string;
  strand: string;
}

export interface QuestionBank {
  domain: DomainId;
  skills: Record<string, Skill>;
  /** Skill map groups, in order (numeracy uses STRANDS from config) */
  strands?: string[];
  questions: Question[];
  /** Reading texts by id */
  passages?: Record<string, Passage>;
  /** sets[year][setId] = ordered question ids, setId like "A1".."F6" */
  sets: Record<string, Record<string, string[]>>;
}

export interface Child {
  id: string;
  name: string;
  year: YearLevel;
  theme?: number;
  sample?: boolean;
  consent?: { at: number; notice: string };
}

export interface Answer {
  v?: string; // answer given
  f?: boolean; // flagged
  seen?: 1;
}

export interface Stage {
  node: string; // A-F
  set: string; // e.g. B2
  qids: string[];
  branchScore?: number; // number right in the previous stage when this one was chosen
}

export interface TestAttempt {
  id: string;
  childId: string;
  domain: DomainId;
  type: 'full' | 'check';
  year: string;
  half: boolean;
  start: number;
  end?: number;
  stages: Stage[];
  queue: string[];
  answers: Record<string, Answer>;
  i: number; // current question index
  max: number; // furthest question reached
  done: boolean;
  remaining: number; // seconds left
  perStage: number;
  total: number;
  z?: number; // zoom
  hideTime?: boolean;
  /** Years 7 and 9: the non-calculator questions are closed and the calculator is open */
  ncDone?: boolean;
  score?: number;
  th?: number; // ability (logits)
  se?: number; // standard error
  pathway?: string;
  answered?: number;
  /** AI feedback on this test, saved so it is only asked for once */
  aiFb?: ResultsFeedback;
}

export interface PracticeItem {
  id: string;
  v?: string; // latest answer
  v1?: string; // first answer
  first?: boolean; // right first time
  state?: 'right' | 'hint' | 'wrong';
}

export interface PracticeAttempt {
  id: string;
  childId: string;
  domain: DomainId;
  type: 'practice' | 'focus';
  year: string;
  skills: string[];
  n: number;
  lvl: number;
  run: number;
  items: PracticeItem[];
  start: number;
  end?: number;
  done: boolean;
  th?: undefined;
}

export type Attempt = TestAttempt | PracticeAttempt | WritingAttempt;

export const isWriting = (a: Attempt): a is WritingAttempt => a.type === 'writing';

export const isTest = (a: Attempt): a is TestAttempt => a.type === 'full' || a.type === 'check';

export interface PricingPlan {
  name: string;
  price: string;
  period: string;
}

export interface Settings {
  /** number correct: [top of low band, top of middle band] */
  branching: Record<string, Record<'A' | 'B' | 'D', [number, number]>>;
  minutes: { full: Record<string, number>; check: Record<string, number> };
  levelCuts: [number, number, number];
  skill: { strong: number; weak: number; min: number };
  showScoreToChild: boolean;
  pricing: { show: boolean; currency: string; plans: PricingPlan[]; freeCheckup: boolean };
}

export interface AppState {
  version: 1;
  children: Child[];
  current: string | null;
  attempts: Attempt[];
  settings: Settings;
  seeded: boolean;
  /** Signed-in user may change site settings (online accounts only) */
  isAdmin?: boolean;
}
