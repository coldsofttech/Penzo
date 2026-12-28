import { expect, it } from 'vitest';
import { greetingFor } from './greetingFor.js';
import { seasonOf, timeOfDay } from './season.js';

const greet = (date, extra) =>
  greetingFor(date, { name: 'Alex', timeZone: 'Europe/London', ...extra });

it('greets by the time of day', () => {
  const at = (hour) => timeOfDay(new Date(2026, 5, 10, hour));
  expect([4, 5, 12, 17, 21].map(at)).toEqual(['night', 'morning', 'afternoon', 'evening', 'night']);
  expect(greet(new Date(2026, 5, 10, 9)).title).toBe('Good morning, Alex');
});

it('reverses seasons south of the equator', () => {
  const december = new Date(2026, 11, 10);
  expect(seasonOf(december, 'Europe/London')).toBe('winter');
  expect(seasonOf(december, 'Australia/Sydney')).toBe('summer');
  expect(seasonOf(new Date(2026, 8, 10), 'Asia/Kolkata')).toBe('autumn');
});

it('marks holidays and birthdays, birthdays first', () => {
  expect(greet(new Date(2026, 11, 25)).title).toBe('Merry Christmas, Alex');
  expect(greet(new Date(2026, 11, 25), { born: '1990-12-25' }).title).toBe('Happy birthday, Alex');
  expect(greet(new Date(2027, 1, 28), { born: '2000-02-29' }).festive).toBe(true);
  expect(greet(new Date(2028, 1, 28), { born: '2000-02-29' }).festive).toBe(false);
});

it('keeps one line for the whole day', () => {
  const line = (hour) => greet(new Date(2026, 5, 8, hour)).line;
  expect(line(1)).toBe(line(23));
});
