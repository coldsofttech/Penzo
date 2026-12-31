/** Widgets added since layouts were first saved: only new profiles get them by themselves. */
const NEW_WIDGETS = ['notifications', 'usage', 'missing'];
// Free plans have no missing statements, and paid plans have no usage.
const planHides = (free) => (free ? 'missing' : 'usage');

const isUntouched = (saved) => Object.keys(saved).length === 0;

const hiding = (saved, id) => ({ ...saved, [id]: { ...saved[id], hidden: true } });

/** The layout to show: a saved one does not gain widgets, and a plan hides what it lacks. */
export function shownLayout(saved, free) {
  let layout = saved;
  if (!isUntouched(saved)) {
    for (const id of NEW_WIDGETS) if (!saved[id]) layout = hiding(layout, id);
  }
  return hiding(layout, planHides(free));
}

/** The layout to keep after `next` was chosen on the page that showed `saved`. */
export function keptLayout(saved, next, free) {
  const first = isUntouched(saved)
    ? Object.fromEntries(NEW_WIDGETS.map((id) => [id, { hidden: false }]))
    : {};
  const kept = { ...first, ...next };
  // Hiding it for the plan is not the profile's choice, so it is not saved.
  const hidden = planHides(free);
  const own = shownLayout(saved, !free)[hidden] ?? first[hidden];
  if (own) kept[hidden] = own;
  else delete kept[hidden];
  return kept;
}

// Drawn by the currency add-on, so offered only with it.
const CONVERTED = ['currency', 'net_worth'];

// Drawn by the reporting add-on.
const CHARTED = 'chart';

// Needs the statements add-on.
const GAPS = 'missing';

/** What can be added on this plan; `converts`, `charts` and `gaps` say which add-ons are there. */
export const onPlan = (options, free, converts = false, charts = false, gaps = false) =>
  options
    .filter((option) => option.value !== planHides(free))
    .filter((option) => gaps || option.value !== GAPS)
    .filter((option) => converts || !CONVERTED.includes(option.value))
    .filter((option) => charts || option.value !== CHARTED)
    .map((option) =>
      [...CONVERTED, CHARTED, GAPS].includes(option.value) ? { ...option, pro: true } : option,
    );
