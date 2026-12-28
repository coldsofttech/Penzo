/** Age groups for junior profiles, youngest first: the oldest age in each, and its lines. */
const BANDS = [
  {
    upTo: 7,
    art: 'toys',
    lines: [
      'Let’s count your coins together!',
      'Every little coin helps your piggy bank grow.',
      'Saving is like building blocks: one at a time.',
    ],
  },
  {
    upTo: 12,
    art: 'adventure',
    lines: [
      'Ready for a money adventure?',
      'What are you saving up for?',
      'Explorers check their treasure. How is yours?',
    ],
  },
  {
    upTo: 17,
    art: 'teen',
    lines: [
      'Set a goal and watch it get closer.',
      'Spend some, save some, and know which is which.',
      'Small habits now pay off later.',
    ],
  },
];

/** Whole years lived on ``date``, from a "YYYY-MM-DD" date of birth. */
export function ageOn(date, born) {
  const [year, month, day] = born.split('-').map(Number);
  const before =
    date.getMonth() + 1 < month || (date.getMonth() + 1 === month && date.getDate() < day);
  return date.getFullYear() - year - (before ? 1 : 0);
}

/** The age group of a junior profile, or null for anyone else. */
export function juniorBand(date, born, type) {
  if (type !== 'junior' || !born) return null;
  const age = ageOn(date, born);
  return BANDS.find((band) => age <= band.upTo) ?? null;
}
