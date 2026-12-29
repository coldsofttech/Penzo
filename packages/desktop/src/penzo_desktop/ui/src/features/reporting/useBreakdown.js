import { getMerchantSpending, getMoney, getSpending } from '../../api/transactions/index.js';
import { useRows } from '../home/useSpending.js';
import { periodFilters } from '../transactions/periods.js';

// Each kind of line in the shape of a category's, which the table reads. `merchant` and
// `account_id` say what a line is, and what to ask for when it is opened.
const ofMerchant = ({ merchant, ...row }) => ({
  ...row,
  merchant,
  category_id: merchant,
  category_name: merchant || 'No merchant',
});

/** Money totals as lines: only those with something spent, the largest first. */
const spentOf = (rows, none, extra) =>
  rows
    .filter((row) => row.money_out_minor > 0)
    .sort((a, b) => b.money_out_minor - a.money_out_minor)
    .map((row) => ({
      currency: row.currency,
      category_id: row.key,
      category_name: row.label || none,
      spent_minor: row.money_out_minor,
      ...extra(row),
    }));

const BREAKDOWNS = {
  category: (filters) => getSpending(filters),
  merchant: (filters) => getMerchantSpending(filters).then((rows) => rows.map(ofMerchant)),
  account: (filters) =>
    getMoney({ ...filters, by: 'account' }).then((rows) =>
      spentOf(rows, 'No account', (row) => ({ account_id: row.key })),
    ),
};

/** What a period's overview lists, `by` "category", "merchant" or "account". */
export function useBreakdown(period, everyone, by) {
  return useRows(JSON.stringify([period, everyone, by]), () =>
    BREAKDOWNS[by]({ ...periodFilters(period), everyone }),
  );
}

/**
 * What an opened line holds: a category's subcategories, a merchant's categories or an
 * account's merchants.
 */
export function useWithin(period, row, everyone) {
  const { merchant, account_id, category_id } = row;
  return useRows(JSON.stringify([period, everyone, merchant, account_id, category_id]), () => {
    const filters = { ...periodFilters(period), everyone };
    if (account_id !== undefined) {
      return getMoney({ ...filters, by: 'merchant', account_id }).then((rows) =>
        spentOf(rows, 'No merchant', () => ({ merchant: true })),
      );
    }
    return getSpending(
      merchant === undefined ? { ...filters, category_id } : { ...filters, merchant },
    );
  });
}
