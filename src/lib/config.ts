import type { DomainId, Settings } from './types';

export interface DomainInfo {
  id: DomainId;
  name: string;
  ready: boolean;
  when?: string;
  /** Where the question bank JSON is served from (public/ folder) */
  dataUrl?: string;
}

// To add a new test area: build its question bank JSON into public/data/<id>.json
// (same shape as numeracy.json), set ready: true and give it a dataUrl.
export const DOMAINS: DomainInfo[] = [
  { id: 'numeracy', name: 'Numeracy', ready: true, dataUrl: '/data/numeracy.json' },
  { id: 'conventions', name: 'Language conventions', ready: false, when: 'Coming next' },
  { id: 'reading', name: 'Reading', ready: false, when: 'Coming next' },
  { id: 'writing', name: 'Writing', ready: false, when: 'Later' },
];

export const DEFAULT_SETTINGS: Settings = {
  branching: {
    '3': { A: [2, 7], B: [5, 10], D: [3, 8] },
    '5': { A: [2, 8], B: [6, 12], D: [4, 10] },
  },
  minutes: { full: { '3': 45, '5': 50 }, check: { '3': 20, '5': 25 } },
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

export const NOT_OFFICIAL =
  'This is an estimate from our practice test. It is not an official NAPLAN result.';
export const PRIVACY_NOTICE_VERSION = 'v0.1-beta';
