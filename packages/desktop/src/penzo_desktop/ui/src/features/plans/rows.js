import plans from '../../config/plans.json';

export const NONE = 'No limit';
export const NOTE = plans.note;

const PLACEHOLDER = /\{([\w.]+)\}/g;

/** The text with each `{path}` filled from `values`, or `unknown` if any of them is not known. */
function fill(text, values, unknown = 'More') {
  let missing = false;
  const filled = text.replace(PLACEHOLDER, (_, path) => {
    const value = path.split('.').reduce((from, key) => from?.[key], values);
    missing ||= value === null || value === undefined;
    return value?.toLocaleString('en-GB');
  });
  return missing ? unknown : filled;
}

/** A cell as `PlanCell` takes it: a tick, text, or a figure with what it holds. */
function cell(value, values) {
  if (typeof value === 'boolean') return value;
  if (typeof value === 'string') return fill(value, values);
  return [fill(value.figure, values, value.unknown), value.about];
}

/** The tables of `pages/plans.json`, with `[name, free, pro]` rows filled from `values`. */
export const sections = (values) =>
  plans.sections.map(({ title, icon, rows }) => ({
    title,
    icon,
    rows: rows.map(({ name, free, pro }) => [name, cell(free, values), cell(pro, values)]),
  }));
