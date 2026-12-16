import type { YearLevel } from '@/lib/types';

/** Look of each year level on the home page and course page. */
export const YEAR_LOOK: Record<YearLevel, { title: string; line: string }> = {
  3: { title: 'Explorers', line: 'Little steps, big discoveries' },
  5: { title: 'Adventurers', line: 'New skills, new worlds' },
  7: { title: 'Navigators', line: 'Chart your own course' },
  9: { title: 'Trailblazers', line: 'Aim high, go further' },
};
