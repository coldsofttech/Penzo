import { expect, it } from 'vitest';
import { greetingFor } from './greetingFor.js';
import { ageOn, juniorBand } from './junior.js';

const today = new Date(2026, 5, 10, 9);
const greet = (born, type) =>
  greetingFor(today, { name: 'Riley', born, type, timeZone: 'Europe/London' });

it('counts whole years, up to and on the birthday', () => {
  expect(ageOn(today, '2016-06-11')).toBe(9);
  expect(ageOn(today, '2016-06-10')).toBe(10);
});

it('groups juniors by age', () => {
  const art = (born) => juniorBand(today, born, 'junior')?.art;
  expect(['2019-01-01', '2018-01-01', '2014-01-01', '2013-01-01'].map(art)).toEqual([
    'toys',
    'adventure',
    'adventure',
    'teen',
  ]);
  expect(juniorBand(today, '2016-01-01', 'adult')).toBeNull();
});

it('gives juniors their own drawing and lines, and adults neither', () => {
  expect(greet('2016-01-01', 'junior').art).toBe('adventure');
  expect(greet('2016-01-01', 'junior').line).not.toBe(greet('1990-01-01', 'adult').line);
  expect(greet('1990-01-01', 'adult').art).toBeNull();
});

it('shows the birthday drawing to juniors and adults', () => {
  expect(greet('2016-06-10', 'junior').art).toBe('birthday');
  expect(greet('1990-06-10', 'adult').art).toBe('birthday');
});
