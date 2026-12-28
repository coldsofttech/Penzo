/** Fixed-date days, by "MM-DD". Festivals that move are left out. */
const HOLIDAYS = {
  '01-01': ['Happy New Year', ['A fresh year, a fresh ledger.', 'New year, new money goals.']],
  '02-14': ['Happy Valentine’s Day', ['The best things aren’t on any statement.']],
  '10-31': ['Happy Halloween', ['Nothing scary about knowing where it went.']],
  '12-24': ['Merry Christmas Eve', ['Last-minute shopping? It all adds up.']],
  '12-25': ['Merry Christmas', ['Enjoy the day. The numbers can wait.']],
  '12-31': ['Happy New Year’s Eve', ['A good night to look back on the year.']],
};

const MOMENTS = {
  birthday: ['Treat yourself today, you’ve earned it.'],
  monthStart: ['A new month. A good time to set a plan.', 'Fresh month, fresh start.'],
  monthEnd: ['Month end: see where it all went.', 'Nearly there. How did this month go?'],
  monday: ['New week, clear view.', 'A quick check now saves surprises later.'],
  friday: ['Happy Friday. Spend the weekend wisely.', 'The weekend is in sight.'],
  weekend: ['Weekends are good for a money catch-up.', 'Take it easy. Your figures are here.'],
};

const SEASON_LINES = {
  spring: ['Spring clean your spending.', 'A good season for new habits.'],
  summer: ['Sunny days: keep an eye on holiday spending.', 'Enjoy the long days.'],
  autumn: ['Cosy season is a good time to review bills.', 'Gather your savings like leaves.'],
  winter: ['Warm up with a quick budget check.', 'Watch those heating bills.'],
};

const monthDay = (date) =>
  `${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;

/** A 29 February birthday is kept on the 28th in other years. */
export function isBirthday(date, born) {
  if (!born) return false;
  const day = born.slice(5);
  const leap = new Date(date.getFullYear(), 1, 29).getMonth() === 1;
  return monthDay(date) === (day === '02-29' && !leap ? '02-28' : day);
}

function moment(date) {
  const day = date.getDate();
  const tomorrow = new Date(date.getFullYear(), date.getMonth(), day + 1);
  if (day === 1) return 'monthStart';
  if (tomorrow.getDate() === 1) return 'monthEnd';
  return { 0: 'weekend', 1: 'monday', 5: 'friday', 6: 'weekend' }[date.getDay()];
}

/** What is special about the day: a title to greet with, if any, and lines to choose from. */
export function occasionOf(date, born, season) {
  if (isBirthday(date, born)) return { title: 'Happy birthday', lines: MOMENTS.birthday };
  const holiday = HOLIDAYS[monthDay(date)];
  if (holiday) return { title: holiday[0], lines: holiday[1] };
  return { title: null, lines: MOMENTS[moment(date)] ?? SEASON_LINES[season] };
}
