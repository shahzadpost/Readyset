// Writing: prompts, the 10 NAPLAN-style marking criteria, and automatic checks.
// The criteria names and score ranges follow the published NAPLAN Writing marking guides
// (narrative out of 47, persuasive out of 48). The level descriptions are our own plain-words
// summaries for parents and children, not ACARA's wording.

export type Genre = 'narrative' | 'persuasive';

export interface WritingPrompt {
  id: string; // W35-N-01
  band: '35' | '79';
  years: number[];
  genre: Genre;
  title: string;
  lead: string[];
  task: string;
  ideas: Record<string, string[]>;
  think: string[];
  remember: string[];
  st: string; // review status
}

export interface WritingBank {
  domain: 'writing';
  /** plan[genre][band] = [heading, hint][] for the planning box */
  plan: Record<Genre, Record<string, [string, string][]>>;
  prompts: WritingPrompt[];
}

export interface AiMark {
  at: number;
  scores: Record<string, number>;
  comments: Record<string, string>;
  overall: string;
  next: string[];
  model?: string;
}

export interface WritingAttempt {
  id: string;
  childId: string;
  domain: 'writing';
  type: 'writing';
  year: string;
  prompt: string; // prompt id
  plan: string;
  text: string;
  start: number;
  end?: number;
  done: boolean;
  remaining: number; // seconds
  total: number; // seconds allowed
  /** Self-check (or parent/teacher) score per criterion id */
  self?: Record<string, number>;
  ai?: AiMark;
}

/** NAPLAN Writing time: Year 3 40 minutes (on paper), Years 5, 7 and 9 42 minutes (online). */
export const writingMinutes = (year: number | string) => (Number(year) === 3 ? 40 : 42);

export const bandOf = (year: number | string): '35' | '79' => (Number(year) <= 5 ? '35' : '79');

/** A rough length guide only: NAPLAN marks quality, not length. */
export const WORD_GUIDE: Record<string, [number, number]> = {
  '3': [120, 250],
  '5': [200, 400],
  '7': [300, 550],
  '9': [350, 650],
};

export interface Criterion {
  id: string;
  name: string;
  /** What the marker looks for, in one line */
  what: string;
  /** levels[score] = what that score looks like (index 0 = score 0) */
  levels: string[];
}

const audience: Criterion = {
  id: 'aud',
  name: 'Audience',
  what: 'Does the writing hold the reader’s interest and suit the reader?',
  levels: [
    'Nothing written, or only copied words from the prompt.',
    'A few words or ideas, but the reader cannot follow them.',
    'A short piece the reader can mostly follow, but it does not try to interest them.',
    'Some attempt to interest the reader, with simple details.',
    'Keeps the reader interested most of the way; the tone mostly suits the task.',
    'Engages the reader well and controls the tone and mood throughout.',
    'Strongly and skilfully engages the reader from start to finish.',
  ],
};
const structureN: Criterion = {
  id: 'str',
  name: 'Text structure',
  what: 'Is there a clear beginning, problem, middle and ending?',
  levels: [
    'No sign of a story structure.',
    'Some events but no clear beginning or ending.',
    'A beginning and a problem, with a weak or missing ending.',
    'A clear beginning, complication and ending that fit together.',
    'A well-shaped story; every part builds towards a satisfying ending.',
  ],
};
const structureP: Criterion = {
  id: 'str',
  name: 'Text structure',
  what: 'Is there an introduction, body and conclusion?',
  levels: [
    'No sign of a persuasive structure.',
    'An opinion is given, but no introduction or conclusion.',
    'An introduction and body; the conclusion is weak or missing.',
    'A clear introduction, body and conclusion.',
    'Introduction, body and conclusion work together to build a strong argument.',
  ],
};
const ideasN: Criterion = {
  id: 'ide',
  name: 'Ideas',
  what: 'Are the story ideas interesting and developed with detail?',
  levels: [
    'No ideas that fit the task.',
    'One or two simple ideas.',
    'Ideas fit the task but are listed rather than developed.',
    'Ideas are developed with some detail.',
    'Ideas are detailed, interesting and well developed.',
    'Ideas are original, thoughtful and explored in depth.',
  ],
};
const ideasP: Criterion = {
  ...ideasN,
  what: 'Are the reasons relevant and explained well?',
  levels: [
    'No ideas that fit the topic.',
    'One or two simple ideas or opinions.',
    'Reasons are given but not explained.',
    'Reasons are explained with some detail or examples.',
    'Reasons are well explained and supported with good examples.',
    'Reasons are thoughtful, well chosen and explained in depth.',
  ],
};
const characterSetting: Criterion = {
  id: 'cs',
  name: 'Character and setting',
  what: 'Do characters and places come alive for the reader?',
  levels: [
    'No characters or setting described.',
    'Characters or a place are named only.',
    'Some description of what characters do or what a place is like.',
    'Characters and setting are described and help the story along.',
    'Characters feel real (thoughts, feelings, actions) and the setting creates a mood.',
  ],
};
const devices: Criterion = {
  id: 'pd',
  name: 'Persuasive devices',
  what: 'Does the writer use techniques that help convince the reader?',
  levels: [
    'No persuasive techniques.',
    'A simple device, such as "I think" or "you should".',
    'A few devices, such as questions to the reader, strong words or repeating a point.',
    'A range of devices that make the argument stronger.',
    'Devices are chosen carefully and used skilfully throughout.',
  ],
};
const vocab: Criterion = {
  id: 'voc',
  name: 'Vocabulary',
  what: 'Are the words varied and precise?',
  levels: [
    'Very few words, or none that make sense.',
    'Simple, everyday words only.',
    'Some interesting or precise words.',
    'A good range of precise words that suit the task.',
    'Many well-chosen, precise words that create effect.',
    'Wide, sophisticated and precise word choice throughout.',
  ],
};
const cohesion: Criterion = {
  id: 'coh',
  name: 'Cohesion',
  what: 'Do ideas link smoothly, so the reader can follow along?',
  levels: [
    'Ideas do not link at all.',
    'Some links, mostly "and" or "then".',
    'Simple linking words and pronouns that mostly work.',
    'A range of linking words keeps the writing easy to follow.',
    'Ideas flow smoothly; links are varied and well controlled.',
  ],
};
const paraN: Criterion = {
  id: 'par',
  name: 'Paragraphing',
  what: 'Is the writing split into paragraphs that make sense?',
  levels: ['No paragraphs.', 'Some paragraphs, used to show a change in time, place or event.', 'Paragraphs are used well all the way through and help the story flow.'],
};
const paraP: Criterion = {
  id: 'par',
  name: 'Paragraphing',
  what: 'Does each paragraph hold one main point?',
  levels: [
    'No paragraphs.',
    'Some paragraphs, but points are mixed together.',
    'Each paragraph mostly holds one main point.',
    'Paragraphs are well organised and make the argument easy to follow.',
  ],
};
const sentences: Criterion = {
  id: 'sen',
  name: 'Sentence structure',
  what: 'Are sentences correct, complete and varied?',
  levels: [
    'No complete sentences.',
    'Some correct simple sentences.',
    'Mostly correct simple sentences; some joined with "and".',
    'Correct simple and compound sentences; some longer sentences.',
    'Mostly correct complex sentences with some variety.',
    'Varied, correct sentences that suit what is being said.',
    'Sentences are varied, controlled and used for effect throughout.',
  ],
};
const punctuation: Criterion = {
  id: 'pun',
  name: 'Punctuation',
  what: 'Are capital letters, full stops and other marks used correctly?',
  levels: [
    'No correct punctuation.',
    'Some capital letters and full stops.',
    'Most sentences start with a capital letter and end with a full stop.',
    'Sentence punctuation is correct; some other marks (commas, question marks, apostrophes).',
    'A range of punctuation, mostly correct (including speech marks or commas in lists).',
    'A wide range of punctuation used correctly and to help the reader.',
  ],
};
const spelling: Criterion = {
  id: 'spe',
  name: 'Spelling',
  what: 'Are words spelt correctly, including harder words?',
  levels: [
    'No words spelt correctly.',
    'A few simple words spelt correctly.',
    'Most simple words correct; harder words often wrong.',
    'Simple and common words correct; some harder words correct.',
    'Most words correct, including many harder words.',
    'Nearly all words correct, including difficult words.',
    'All words correct, including a range of difficult words.',
  ],
};

export const CRITERIA: Record<Genre, Criterion[]> = {
  narrative: [audience, structureN, ideasN, characterSetting, vocab, cohesion, paraN, sentences, punctuation, spelling],
  persuasive: [audience, structureP, ideasP, devices, vocab, cohesion, paraP, sentences, punctuation, spelling],
};

export const maxScore = (g: Genre) => CRITERIA[g].reduce((n, c) => n + c.levels.length - 1, 0);

// ---------------------------------------------------------------- automatic checks

export interface TextStats {
  words: number;
  sentences: number;
  paragraphs: number;
  avgSentence: number;
  longestSentence: number;
  /** sentences that start with a lower-case letter */
  noCapital: number;
  /** text does not end with . ! ? or a closing quote after one */
  noEndMark: boolean;
  /** lower-case " i " used as a word */
  lowerI: number;
  /** linking words found (deduplicated) */
  links: string[];
  /** sentences starting with the same word, most repeated */
  sameStart?: [string, number];
  /** words used a lot (not counting small words) */
  repeated: [string, number][];
  /** "and then" style run-ons: sentences with 3 or more "and" */
  andRuns: number;
  questions: number;
  exclaims: number;
  dialogue: boolean;
  /** persuasive-style words found */
  persuasive: string[];
}

const LINKS = [
  'however', 'although', 'because', 'therefore', 'meanwhile', 'suddenly', 'finally', 'eventually', 'afterwards',
  'firstly', 'secondly', 'thirdly', 'next', 'later', 'moreover', 'furthermore', 'in addition', 'for example',
  'for instance', 'as a result', 'on the other hand', 'in conclusion', 'to sum up', 'unless', 'while', 'since',
  'despite', 'instead', 'consequently', 'otherwise', 'whereas', 'even though', 'after that', 'in the end', 'besides',
];
const PERSUADE = [
  'should', 'must', 'clearly', 'obviously', 'surely', 'definitely', 'everyone', 'imagine', 'think about',
  'it is important', 'without a doubt', 'i strongly', 'i believe', 'in my opinion', 'some people', 'experts',
  'research', 'percent', '%', 'never', 'always', 'vital', 'essential', 'unfair', 'benefit',
];
const SMALL = new Set(
  ('the a an and or but so to of in on at for with was were is are be been it its he she they them his her their i me my we us our you your ' +
    'that this then there these those as by from had has have not no do did said up out into if all very just what when who which would could will can one')
    .split(' '),
);

export function textStats(text: string): TextStats {
  const t = text.replace(/\r/g, '').trim();
  const words = t ? t.split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)) : [];
  const paragraphs = t ? t.split(/\n\s*\n|\n(?=\s{2,})/).filter((p) => p.trim()).length : 0;
  // Split into sentences at . ! ? (keeping closing quotes), ignoring empty bits.
  const sents = t
    .replace(/\n+/g, ' ')
    .split(/(?<=[.!?]["'”’)]?)\s+/)
    .map((s) => s.trim())
    .filter((s) => /[A-Za-z]/.test(s));
  const lens = sents.map((s) => s.split(/\s+/).length);
  const lower = ' ' + t.toLowerCase().replace(/[^a-z0-9%'\s-]/g, ' ').replace(/\s+/g, ' ') + ' ';
  const has = (w: string) => lower.includes(` ${w} `);
  const counts: Record<string, number> = {};
  for (const w of words) {
    const k = w.toLowerCase().replace(/[^a-z']/g, '');
    if (k.length > 2 && !SMALL.has(k)) counts[k] = (counts[k] || 0) + 1;
  }
  const limit = Math.max(4, Math.round(words.length / 40));
  const repeated = Object.entries(counts)
    .filter(([, n]) => n >= limit)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);
  const starts: Record<string, number> = {};
  for (const s of sents) {
    const w = s.replace(/^["'“‘]/, '').split(/\s+/)[0]?.toLowerCase().replace(/[^a-z]/g, '');
    if (w) starts[w] = (starts[w] || 0) + 1;
  }
  const topStart = Object.entries(starts).sort((a, b) => b[1] - a[1])[0];
  return {
    words: words.length,
    sentences: sents.length,
    paragraphs,
    avgSentence: sents.length ? Math.round((words.length / sents.length) * 10) / 10 : 0,
    longestSentence: lens.length ? Math.max(...lens) : 0,
    noCapital: sents.filter((s) => /^["'“‘(]?[a-z]/.test(s)).length,
    noEndMark: !!t && !/[.!?]["'”’)]?$/.test(t),
    lowerI: (t.match(/(^|[\s"“])i(?=[\s',.!?’])/g) || []).length,
    links: LINKS.filter((w) => has(w)),
    sameStart: topStart && topStart[1] >= 4 && topStart[1] / sents.length > 0.25 ? [topStart[0], topStart[1]] : undefined,
    repeated,
    andRuns: sents.filter((s) => (s.toLowerCase().match(/\band\b/g) || []).length >= 3).length,
    questions: (t.match(/\?/g) || []).length,
    exclaims: (t.match(/!/g) || []).length,
    dialogue: /["“][^"”]{2,}[,.!?]["”]/.test(t),
    persuasive: PERSUADE.filter((w) => (w === '%' ? t.includes('%') : has(w))),
  };
}

export interface Tip {
  ok: boolean;
  /** criterion id it relates to */
  c: string;
  text: string;
}

/** Plain-words tips from the automatic checks. They point at criteria; they are not scores. */
export function autoTips(s: TextStats, genre: Genre, year: number | string): Tip[] {
  const [lo, hi] = WORD_GUIDE[String(year)] ?? [200, 400];
  const tips: Tip[] = [];
  if (s.words < lo)
    tips.push({ ok: false, c: 'ide', text: `${s.words} words. Year ${year} writers often manage about ${lo} to ${hi} in the time. More detail would help your ideas.` });
  else tips.push({ ok: true, c: 'ide', text: `${s.words} words: a good length for Year ${year} (length alone does not earn marks).` });
  const needPar = genre === 'persuasive' ? 4 : 3;
  if (s.paragraphs < 2) tips.push({ ok: false, c: 'par', text: 'Everything is in one paragraph. Start a new paragraph for each new time, place, event or reason (leave an empty line).' });
  else if (s.paragraphs < needPar)
    tips.push({ ok: false, c: 'par', text: `${s.paragraphs} paragraphs. ${genre === 'persuasive' ? 'Try introduction, one per reason, and a conclusion.' : 'Try a paragraph for the beginning, each main event, and the ending.'}` });
  else tips.push({ ok: true, c: 'par', text: `${s.paragraphs} paragraphs.` });
  if (s.noCapital) tips.push({ ok: false, c: 'pun', text: `${s.noCapital} sentence${s.noCapital > 1 ? 's start' : ' starts'} with a small letter. Every sentence starts with a capital.` });
  if (s.lowerI) tips.push({ ok: false, c: 'pun', text: 'When you mean yourself, "I" is always a capital letter.' });
  if (s.noEndMark) tips.push({ ok: false, c: 'pun', text: 'The last sentence has no full stop.' });
  if (s.sentences && s.avgSentence > 28)
    tips.push({ ok: false, c: 'sen', text: `Sentences are very long (about ${s.avgSentence} words each). Check for sentences that run on; split some with a full stop.` });
  if (s.andRuns) tips.push({ ok: false, c: 'sen', text: `${s.andRuns} sentence${s.andRuns > 1 ? 's use' : ' uses'} "and" three or more times. Break them up or use other joining words.` });
  if (s.sentences >= 5 && s.avgSentence < 7) tips.push({ ok: false, c: 'sen', text: 'Sentences are all short. Join some ideas with words like because, when, although or while.' });
  if (s.sameStart) tips.push({ ok: false, c: 'sen', text: `${s.sameStart[1]} sentences start with "${s.sameStart[0]}". Vary how sentences begin.` });
  if (s.links.length >= 3) tips.push({ ok: true, c: 'coh', text: `Good linking words: ${s.links.slice(0, 6).join(', ')}.` });
  else tips.push({ ok: false, c: 'coh', text: `Few linking words${s.links.length ? ` (${s.links.join(', ')})` : ''}. Try ${genre === 'persuasive' ? 'firstly, however, for example, as a result, in conclusion' : 'suddenly, meanwhile, after that, although, in the end'}.` });
  if (s.repeated.length) tips.push({ ok: false, c: 'voc', text: `Words used a lot: ${s.repeated.map(([w, n]) => `${w} (${n})`).join(', ')}. Could you swap some for more precise words?` });
  if (genre === 'persuasive') {
    if (s.persuasive.length >= 3 || s.questions) tips.push({ ok: true, c: 'pd', text: `Persuasive language found: ${[...s.persuasive.slice(0, 5), ...(s.questions ? ['questions to the reader'] : [])].join(', ')}.` });
    else tips.push({ ok: false, c: 'pd', text: 'Not many persuasive techniques yet. Try a question to the reader, strong words (must, clearly), or an example.' });
  } else {
    if (s.dialogue) tips.push({ ok: true, c: 'cs', text: 'Uses dialogue (speech) to bring characters to life.' });
  }
  return tips;
}

export const wordCount = (t: string) => (t.trim() ? t.trim().split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).length : 0);
