/** Widgets added since layouts were first saved: only new profiles get them by themselves. */
const NEW_WIDGETS = ['notifications', 'usage'];
const FREE_ONLY = 'usage';

const isUntouched = (saved) => Object.keys(saved).length === 0;

const hiding = (saved, id) => ({ ...saved, [id]: { ...saved[id], hidden: true } });

/** The layout to show: a saved one does not gain widgets, and a paid plan has no usage. */
export function shownLayout(saved, free) {
  let layout = saved;
  if (!isUntouched(saved)) {
    for (const id of NEW_WIDGETS) if (!saved[id]) layout = hiding(layout, id);
  }
  return free ? layout : hiding(layout, FREE_ONLY);
}

/** The layout to keep after `next` was chosen on the page that showed `saved`. */
export function keptLayout(saved, next, free) {
  const first = isUntouched(saved)
    ? Object.fromEntries(NEW_WIDGETS.map((id) => [id, { hidden: false }]))
    : {};
  const kept = { ...first, ...next };
  // Hiding it for the plan is not the profile's choice, so it is not saved.
  if (!free) {
    const own = shownLayout(saved, true)[FREE_ONLY] ?? first[FREE_ONLY];
    if (own) kept[FREE_ONLY] = own;
    else delete kept[FREE_ONLY];
  }
  return kept;
}

// Drawn by the currency add-on, so offered only with it.
const CONVERTED = ['currency', 'net_worth'];

// Drawn by the reporting add-on.
const CHARTED = 'chart';

/** What can be added on this plan; `converts` and `charts` say those add-ons are there. */
export const onPlan = (options, free, converts = false, charts = false) =>
  options
    .filter((option) => free || option.value !== FREE_ONLY)
    .filter((option) => converts || !CONVERTED.includes(option.value))
    .filter((option) => charts || option.value !== CHARTED)
    .map((option) =>
      CONVERTED.includes(option.value) || option.value === CHARTED
        ? { ...option, pro: true }
        : option,
    );
