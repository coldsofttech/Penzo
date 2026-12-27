import { formatMoney, statementBalances, totals } from './review.js';

/** What the statement adds up to, on one line. A balance the file lacks shows as a dash. */
export default function StatementSummary({ staged, rows }) {
  const { opening, closing } = statementBalances(staged.rows, staged.mapping?.invert);
  const sum = totals(rows, staged.exponent);
  const money = (minor) => formatMoney(minor, staged);
  const figures = [
    ['Open', money(opening)],
    ['In', money(sum.moneyIn), 'amount-in'],
    ['Out', money(sum.moneyOut), 'amount-out'],
    ['Close', money(closing)],
    ['Ticked', `${sum.count} of ${rows.length}`],
    ['Already saved', sum.duplicates],
  ];
  return (
    <dl className="import-summary" aria-label="Statement summary">
      {figures.map(([label, value, tone]) => (
        <div key={label}>
          <dt>{label}</dt>
          <dd className={tone}>{value}</dd>
        </div>
      ))}
    </dl>
  );
}
