const WHEN = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });

/** A date and time in the reader's own format and time zone, or nothing if there is none. */
export const dateTime = (value) => (value ? WHEN.format(new Date(value)) : '');

/** What one notification shows in each column, and what it is sorted by. */
export const tableRow = (item) => ({
  item,
  values: {
    name: item.title,
    type: item.type,
    details: item.text,
    status: item.outcome || (item.resolved ? '' : 'Pending'),
    // Sorted by the time itself, not by how it is written.
    added: item.created_at ?? '',
  },
});
