import type { Question } from './types';

// "Try the buttons" test: one question of each answer type, so a child can practise
// the controls before a real test. Our own easy questions; answers are not saved or scored.
// (DEMO-7 is a Language conventions style question: tap a place in the sentence.)
const base = { y: 3 as const, sk: '', d: 1, dg: '', tw: [], ex: '', h: '', pool: 'practice' as const, st: 'demo' };

export const DEMO_QUESTIONS: Question[] = [
  {
    ...base,
    id: 'DEMO-1',
    fmt: 'mc',
    t: 'Mia has 3 bags. Each bag has 5 apples. How many apples does Mia have altogether?',
    o: [['8', ''], ['15', ''], ['35', ''], ['53', '']],
    a: '15',
  },
  {
    ...base,
    id: 'DEMO-2',
    fmt: 'typed',
    t: 'Type the answer in the box. What is 46 + 27?',
    o: [],
    a: '73',
  },
  {
    ...base,
    id: 'DEMO-3',
    fmt: 'multi',
    t: 'Which two of these are equal to 12?',
    o: [['3 × 4', ''], ['6 + 5', ''], ['2 × 6', ''], ['7 + 4', '']],
    a: '3 × 4|2 × 6',
  },
  {
    ...base,
    id: 'DEMO-4',
    fmt: 'grid',
    t: 'Is each number odd or even? Choose one box in each row.',
    o: [],
    rows: ['14', '9', '30'],
    cols: ['Odd', 'Even'],
    a: '1|0|1',
  },
  {
    ...base,
    id: 'DEMO-5',
    fmt: 'order',
    t: 'Put these numbers in order from smallest to largest.',
    o: [['305', ''], ['53', ''], ['350', ''], ['35', '']],
    slots: ['Smallest', '', '', 'Largest'],
    a: '35|53|305|350',
  },
  {
    ...base,
    id: 'DEMO-6',
    fmt: 'match',
    t: 'Match each thing with the best unit to measure it.',
    rows: ['How heavy a dog is', 'How long a pencil is', 'How much water a bath holds'],
    o: [['litres', ''], ['kilograms', ''], ['centimetres', '']],
    a: 'kilograms|centimetres|litres',
  },
  {
    ...base,
    id: 'DEMO-7',
    fmt: 'pick',
    t: 'Where should the missing comma go? Tap the bubble.',
    ln: 'We packed hats, towels drinks and sunscreen.',
    o: [['g1', ''], ['g3', ''], ['g4', ''], ['g5', '']],
    a: 'g3',
  },
];

/** Two sections of three, so the child also sees the end-of-section screen */
export const DEMO_SECTIONS = [DEMO_QUESTIONS.slice(0, 3), DEMO_QUESTIONS.slice(3)];
