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

it('shows missing statements only on a paid plan, to new profiles until added', () => {
  expect(shown({}, false, 'missing')).toBe(true);
  expect(shown({}, true, 'missing')).toBe(false);
  expect(shown({ balance: { size: 'wide' } }, false, 'missing')).toBe(false);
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
