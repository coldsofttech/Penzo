import { assignable, categoryOptions } from '../../shared/categoryOptions.js';
import { transferIds } from './transfer.js';

/** Money in is never spend, unless it is a refund; money out is never income. */
const suits = (type, direction, refund) =>
  direction === 'in' ? refund || type !== 'spend' : type !== 'income';

// The shipped Income - Refunds. Its id is the same in every family, even once renamed.
const REFUNDS = '6f67d708-06b1-5147-b8f3-853ac888fbaa';

/** The category a refund starts in, or '' when the family has removed it. */
export const refundCategoryId = (categories) =>
  categories.some((each) => each.id === REFUNDS) ? REFUNDS : '';

/** Whether the transaction being edited is money back: a refund, or under a spend category. */
export const isRefund = (transaction, categories) =>
  transaction?.amount_minor > 0 &&
  (transaction.category_id === refundCategoryId(categories) ||
    categories.some((each) => each.id === transaction.category_id && each.type === 'spend'));

/**
 * The categories that suit the direction. An edited transaction also keeps its own. A transfer
 * takes only the Transfers categories, and nothing else does.
 */
export function categoryChoices(categories, transaction, direction, refund, transfer = false) {
  const transfers = transferIds(categories);
  if (transfer)
    return categoryOptions(assignable(categories)).filter(({ value }) => transfers.has(value));
  const own = transaction?.category_id;
  if (refund && direction === 'in') {
    const usual = refundCategoryId(categories);
    const spend = new Set(
      categories.filter((each) => each.type === 'spend').map((each) => each.id),
    );
    const back = categoryOptions(categories).filter(
      ({ value }) => value === usual || value === own || spend.has(value),
    );
    // Refunds first, as it is what a refund starts in.
    back.sort((a, b) => (b.value === usual) - (a.value === usual));
    // Without a Refunds category, a new refund is still worked out from its details.
    if (usual || transaction) return back;
    return [{ value: '', label: 'Auto-detect', icon: 'magic' }, ...back];
  }
  const types = new Map(categories.map((each) => [each.id, each.type]));
  const choices = categoryOptions(categories).filter(
    ({ value }) =>
      !transfers.has(value) && (value === own || suits(types.get(value), direction, refund)),
  );
  if (!transaction) return [{ value: '', label: 'Auto-detect', icon: 'magic' }, ...choices];
  // A category of another plan or profile stays as it is.
  if (types.has(own)) return choices;
  return [...choices, { value: own, label: transaction.category_name, icon: 'tag' }];
}
