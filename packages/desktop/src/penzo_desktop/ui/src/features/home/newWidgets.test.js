import { expect, it } from 'vitest';
import { keptLayout, onPlan, shownLayout } from './newWidgets.js';
import { addable, settingsFor } from './widgets.js';

const shown = (saved, free, id) => !settingsFor(shownLayout(saved, free), id).hidden;

it('shows a new profile both new widgets, and keeps them once it saves', () => {
  expect(shown({}, true, 'usage')).toBe(true);
  expect(shown({}, true, 'notifications')).toBe(true);
  const kept = keptLayout({}, { balance: { hidden: true } }, true);
  expect(shown(kept, true, 'usage')).toBe(true);
});

it('does not add widgets to a saved layout, but offers them', () => {
  const saved = { balance: { size: 'wide' } };
  expect(shown(saved, true, 'usage')).toBe(false);
  expect(shown(saved, true, 'notifications')).toBe(false);
  const offered = addable(shownLayout(saved, true)).map((option) => option.value);
  expect(offered).toEqual(expect.arrayContaining(['usage', 'notifications']));
});

it('neither shows nor offers plan usage on a paid plan, and keeps what was chosen', () => {
  const saved = { usage: { hidden: false, size: 'wide' } };
  expect(shown(saved, false, 'usage')).toBe(false);
  const options = onPlan(addable(shownLayout(saved, false)), false);
  expect(options.map((option) => option.value)).not.toContain('usage');
  const next = { ...shownLayout(saved, false), balance: { hidden: true } };
  expect(keptLayout(saved, next, false).usage).toEqual(saved.usage);
  expect(keptLayout({}, shownLayout({}, false), false).usage).toEqual({ hidden: false });
});

it('offers missing items on a paid plan only, and starts no page with them', () => {
  expect(shown({}, false, 'missing')).toBe(false);
  expect(shown({}, true, 'missing')).toBe(false);
  expect(shown({ missing: { hidden: false } }, false, 'missing')).toBe(true);
  const offered = (free, gaps) =>
    onPlan(addable({ missing: { hidden: true } }), free, false, false, gaps).map((o) => o.value);
  expect(offered(false, true)).toContain('missing');
  expect(offered(false, false)).not.toContain('missing');
  expect(offered(true, true)).not.toContain('missing');
});

it('offers no regular payments widgets on the Free plan', () => {
  const offered = onPlan(addable({}), true, false, false, false, false).map((o) => o.value);
  expect(offered).not.toContain('regular_upcoming');
  expect(offered).not.toContain('regular_changes');
});

it('shows plan usage to the admin only, and offers no transfer review on Free', () => {
  expect(settingsFor(shownLayout({}, true, false), 'usage').hidden).toBe(true);
  const offered = onPlan(
    addable(shownLayout({}, true, false)),
    true,
    false,
    false,
    false,
    false,
    false,
  );
  expect(offered.map((option) => option.value)).not.toContain('usage');
  expect(offered.map((option) => option.value)).not.toContain('review');
  const saved = { review: { hidden: false } };
  expect(shown(saved, true, 'review')).toBe(false);
  expect(keptLayout(saved, shownLayout(saved, true), true).review).toEqual(saved.review);
});

it('starts a new page with its own sizes, and never applies them over a changed one', () => {
  const size = (saved, id) => settingsFor(shownLayout(saved, true), id).size;
  expect(size({}, 'balance')).toBe('square');
  const first = shownLayout({}, true);
  const kept = keptLayout({}, { ...first, balance: { size: 'wide' } }, true);
  expect(size(kept, 'balance')).toBe('wide');
  expect(size(kept, 'money')).toBe('square');
  expect(size({ balance: { column: 1 } }, 'balance')).toBe('tall');
});
