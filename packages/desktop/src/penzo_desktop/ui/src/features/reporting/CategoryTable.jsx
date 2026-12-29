import CategoryRows from './CategoryRows.jsx';
import { openedKey } from './useOpened.js';

const HEADINGS = { category: 'Category', merchant: 'Merchant', account: 'Account' };

/** Spending by category, merchant or account in one currency, each row opening to what is in it. */
export default function CategoryTable({ rows, currency, by, opened, onToggle, ...within }) {
  const heading = HEADINGS[by];
  const total = rows.reduce((sum, row) => sum + Math.max(row.spent_minor, 0), 0);
  return (
    <table
      className="report-table"
      aria-label={`Spending by ${heading.toLowerCase()}, ${currency}`}
    >
      <thead>
        <tr>
          <th scope="col">{heading}</th>
          <th scope="col">Spent</th>
          <th scope="col">Share</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <CategoryRows
            key={row.category_id}
            row={row}
            open={opened.has(openedKey(row))}
            onToggle={() => onToggle(row)}
            total={total}
            {...within}
          />
        ))}
      </tbody>
    </table>
  );
}
