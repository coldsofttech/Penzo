import { juniorBand } from './junior.js';
import { isBirthday, occasionOf } from './occasions.js';
import { seasonOf, timeOfDay } from './season.js';

const TITLES = {
  morning: 'Good morning',
  afternoon: 'Good afternoon',
  evening: 'Good evening',
  night: 'Hello',
};
const DAY_MS = 86_400_000;

export function greetingFor(now, { name, born, type, timeZone }) {
  const time = timeOfDay(now);
  const season = seasonOf(now, timeZone);
  const occasion = occasionOf(now, born, season);
  const { title } = occasion;
  const birthday = isBirthday(now, born);
  const band = juniorBand(now, born, type);
  // Juniors get lines for their age on ordinary days; special days keep their own.
  const lines = band && title === null ? band.lines : occasion.lines;
  // Counted from the local date, so the line stays the same all day.
  const day = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / DAY_MS;
  return {
    time,
    season,
    festive: title !== null,
    // The drawing behind the banner: birthdays for anyone, otherwise juniors only.
    art: birthday ? 'birthday' : (band?.art ?? null),
    title: `${title ?? TITLES[time]}, ${name}`,
    line: lines[day % lines.length],
  };
}
