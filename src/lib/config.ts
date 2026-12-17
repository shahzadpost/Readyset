import type { DomainId, Settings, YearLevel } from './types';

/** Year levels the site offers. */
export const YEARS: YearLevel[] = [3, 5, 7, 9];
/** Questions in each test section (one set), per year level. */
export const SET_SIZE: Record<string, number> = { '3': 12, '5': 14, '7': 16, '9': 16 };
/** Years 7 and 9 start with a non-calculator part and then get an on-screen calculator. */
export const hasCalculator = (year: number | string, domain: DomainId | string = 'numeracy') =>
  Number(year) >= 7 && domainInfo(domain).tools;

export interface DomainInfo {
  id: DomainId;
  name: string;
  ready: boolean;
  when?: string;
  /** Where the question bank JSON is served from (public/ folder) */
  dataUrl?: string;
  /** Test length in minutes by year. Numeracy leaves this out and uses Settings.minutes (editable). */
  minutes?: { full: Record<string, number>; check: Record<string, number> };
  /** What the play button reads: every question, only spelling words (q.say), or nothing (reading is a reading test) */
  audio: 'all' | 'say' | 'none';
  /** Ruler, protractor and (Years 7 and 9) calculator */
  tools: boolean;
}

// To add a new test area: build its question bank JSON into public/data/<id>.json
// (same shape as numeracy.json), set ready: true and give it a dataUrl.
export const DOMAINS: DomainInfo[] = [
  { id: 'numeracy', name: 'Numeracy', ready: true, dataUrl: '/data/numeracy.json', audio: 'all', tools: true },
  {
    id: 'conventions',
    name: 'Language conventions',
    ready: true,
    dataUrl: '/data/conventions.json',
    // NAPLAN Online: 45 minutes for every year
    minutes: { full: { '3': 45, '5': 45, '7': 45, '9': 45 }, check: { '3': 20, '5': 20, '7': 25, '9': 25 } },
    audio: 'say',
    tools: false,
  },
  {
    id: 'reading',
    name: 'Reading',
    ready: true,
    dataUrl: '/data/reading.json',
    // NAPLAN Online: Year 3 45 minutes, Years 5, 7 and 9 65 minutes
    minutes: { full: { '3': 45, '5': 65, '7': 65, '9': 65 }, check: { '3': 25, '5': 35, '7': 35, '9': 35 } },
    audio: 'none',
    tools: false,
  },
  // Writing is one prompt, not a question bank: prompts in public/data/writing.json, pages in src/app/writing/.
  { id: 'writing', name: 'Writing', ready: true, audio: 'none', tools: false },
];

export const domainInfo = (id: DomainId | string): DomainInfo => DOMAINS.find((d) => d.id === id) ?? DOMAINS[0];

/** Minutes allowed for a test in this domain */
export function testMinutes(settings: Settings, domain: DomainId | string, type: 'full' | 'check', year: number | string) {
  const d = domainInfo(domain);
  return (d.minutes ?? settings.minutes)[type][String(year)] ?? settings.minutes[type][String(year)];
}

export const DEFAULT_SETTINGS: Settings = {
  branching: {
    '3': { A: [2, 7], B: [5, 10], D: [3, 8] },
    '5': { A: [2, 8], B: [6, 12], D: [4, 10] },
    '7': { A: [2, 9], B: [7, 13], D: [5, 11] },
    '9': { A: [2, 9], B: [7, 13], D: [5, 11] },
  },
  // Years 7 and 9 match NAPLAN Online: 48 questions in 65 minutes
  minutes: { full: { '3': 45, '5': 50, '7': 65, '9': 65 }, check: { '3': 20, '5': 25, '7': 33, '9': 33 } },
  levelCuts: [-1.5, -0.45, 1.25], // provisional, in logits, until teacher standard-setting
  skill: { strong: 0.75, weak: 0.45, min: 3 },
  showScoreToChild: true,
  pricing: {
    show: false,
    currency: 'AUD',
    plans: [
      { name: 'Monthly', price: '', period: 'month' },
      { name: 'Yearly', price: '', period: 'year' },
    ],
    freeCheckup: true,
  },
};

export const LEVELS = ['Needs additional support', 'Developing', 'Strong', 'Exceeding'];
export const STRANDS = ['Number', 'Algebra', 'Measurement', 'Space', 'Data', 'Probability'];
export const THEMES: [string, string][] = [
  ['White', '#ffffff'],
  ['Blue', '#dcebfb'],
  ['Green', '#dcf2e1'],
  ['Lilac', '#ebe2f7'],
  ['Yellow', '#fdf5c4'],
];
export const STATUS_LABEL = {
  g: 'Strong',
  a: 'Working on it',
  r: 'Needs practice',
  n: 'Not enough answers yet',
} as const;
export type SkillStatus = keyof typeof STATUS_LABEL;

/** AI feedback on test results (Get feedback card + /api/results-feedback). Off by owner's request, 17 Dec 2026.
 *  Set to true to bring it back. The Writing AI marker is separate and not affected. */
export const RESULTS_AI_ON = false;

export const NOT_OFFICIAL =
  'This is an estimate from our practice test. It is not an official NAPLAN result.';
export const PRIVACY_NOTICE_VERSION = 'v0.1-beta';
/** Where parents write for help (shown on /support and in footers). Swap for a domain address before launch. */
export const CONTACT_EMAIL = 'shahzadpost@gmail.com';

/** Saved settings filled in with defaults, so years and options added later still have values. */
export function withDefaults(saved?: Partial<Settings> | null): Settings {
  const d = structuredClone(DEFAULT_SETTINGS);
  if (!saved) return d;
  return {
    ...d,
    ...saved,
    branching: { ...d.branching, ...(saved.branching || {}) },
    minutes: {
      full: { ...d.minutes.full, ...(saved.minutes?.full || {}) },
      check: { ...d.minutes.check, ...(saved.minutes?.check || {}) },
    },
  };
}
