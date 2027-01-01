/** Widgets added since layouts were first saved: only new profiles get them by themselves. */
const NEW_WIDGETS = ['notifications', 'usage'];
// Drawn by the regular payments add-on.
const REGULAR = ['regular_upcoming', 'regular_changes'];
// Free plans have no missing items, regular payments or transfer suggestions, and paid plans
// have no usage. Usage is the admin's.
const planHides = (free, admin) => {
  if (!free) return ['usage'];
  return ['missing', 'review', ...REGULAR, ...(admin ? [] : ['usage'])];
};

// The sizes a page starts with. They are saved with the first change, and never applied again.
const FIRST_SIZES = {
  balance: { size: 'square' },
  money: { size: 'square' },
  notifications: { size: 'square' },
};

const isUntouched = (saved) => Object.keys(saved).length === 0;

const hiding = (saved, id) => ({ ...saved, [id]: { ...saved[id], hidden: true } });

// A saved layout does not gain the widgets added since.
function withoutNew(saved) {
  let layout = saved;
  if (!isUntouched(saved)) {
    for (const id of NEW_WIDGETS) if (!saved[id]) layout = hiding(layout, id);
  }
  return layout;
}

/** The layout to show: a saved one does not gain widgets, and a plan hides what it lacks. */
export const shownLayout = (saved, free, admin = true) =>
  planHides(free, admin).reduce(hiding, isUntouched(saved) ? FIRST_SIZES : withoutNew(saved));

/** The layout to keep after `next` was chosen on the page that showed `saved`. */
export function keptLayout(saved, next, free, admin = true) {
  const first = isUntouched(saved)
    ? Object.fromEntries(NEW_WIDGETS.map((id) => [id, { hidden: false }]))
    : {};
  const kept = { ...first, ...next };
  // Hiding them for the plan is not the profile's choice, so it is not saved.
  const own = withoutNew(saved);
  for (const hidden of planHides(free, admin)) {
    const chosen = own[hidden] ?? first[hidden];
    if (chosen) kept[hidden] = chosen;
    else delete kept[hidden];
  }
  return kept;
}

// Drawn by the currency add-on, so offered only with it.
const CONVERTED = ['currency', 'net_worth'];

// Drawn by the reporting add-on.
const CHARTED = 'chart';

// Needs the statements add-on.
const GAPS = 'missing';

/** What can be added on this plan; the flags say which add-ons are there. */
export const onPlan = (options, free, converts, charts, gaps, regular, admin = true) =>
  options
    .filter((option) => !planHides(free, admin).includes(option.value))
    .filter((option) => regular || !REGULAR.includes(option.value))
    .filter((option) => gaps || option.value !== GAPS)
    .filter((option) => converts || !CONVERTED.includes(option.value))
    .filter((option) => charts || option.value !== CHARTED)
    .map((option) =>
      [...CONVERTED, CHARTED, GAPS, ...REGULAR].includes(option.value)
        ? { ...option, pro: true }
        : option,
    );
