/**
 * One currency's categories as chart slices, with each one's share of the total.
 * Only the top `shown` are listed; the rest share one grey slice of the ring.
 */
export function toSlices(rows, shown = 5) {
  const total = rows.reduce((sum, row) => sum + row.spent_minor, 0);
  // Refunds can leave a category below zero. It is listed, but takes no part of the ring.
  const ringed = rows.reduce((sum, row) => sum + Math.max(row.spent_minor, 0), 0) || 1;
  const slices = rows.slice(0, shown).map((row, index) => ({
    id: row.category_id,
    name: row.category_name,
    minor: row.spent_minor,
    tone: index + 1,
  }));
  const rest = rows.slice(shown).reduce((sum, row) => sum + row.spent_minor, 0);
  if (rest) {
    slices.push({ id: null, name: 'Everything else', minor: rest, tone: 'rest', unlisted: true });
  }
  let before = 0;
  return {
    total,
    slices: slices.map((slice) => {
      const share = (Math.max(slice.minor, 0) / ringed) * 100;
      const placed = { ...slice, share, before };
      before += share;
      return placed;
    }),
  };
}

/** A share as a whole percentage; a sliver is not shown as nothing. */
export const percent = (share) => {
  if (share <= 0) return '0%';
  return share < 1 ? '<1%' : `${Math.round(share)}%`;
};
