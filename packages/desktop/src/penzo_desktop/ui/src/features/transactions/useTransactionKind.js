import { useState } from 'react';
import { categoryChoices, isRefund, refundCategoryId } from './categoryChoices.js';
import { categoryFor, defaultTransferId, isTransfer, transferIds } from './transfer.js';

/** Whether the form is a refund or a transfer, and what switching either changes. */
export function useTransactionKind({ transaction, categories, others, setValues }) {
  const [refund, setRefund] = useState(() => isRefund(transaction, categories));
  const [transfer, setTransfer] = useState(() => isTransfer(transaction, categories));
  // A category that no longer suits goes back to where it started.
  const turn = (values, direction, isBack, asTransfer = transfer) => {
    const allowed = categoryChoices(categories, transaction, direction, isBack, asTransfer);
    const kept = allowed.some((each) => each.value === values.category_id);
    let category_id = kept ? values.category_id : (transaction?.category_id ?? '');
    // Switching Refund on or off picks its category, or lets go of it.
    if (isBack !== refund) {
      category_id = isBack ? refundCategoryId(categories) : (transaction?.category_id ?? '');
    }
    setRefund(isBack);
    setValues((last) => ({ ...last, direction, category_id }));
  };
  const switchTransfer = (on) => {
    const own = transaction?.category_id;
    const ids = transferIds(categories);
    const usual = on ? defaultTransferId(categories) : '';
    const category_id = own && ids.has(own) === on ? own : usual;
    const first = transaction?.transfer_account_id ?? '';
    const target = others.find((each) => each.id === first);
    setTransfer(on);
    setRefund(false);
    setValues((last) => ({
      ...last,
      category_id: on ? categoryFor(categories, target, last.merchant, category_id) : category_id,
      transfer_account_id: on ? first : '',
    }));
  };
  const asRefund = (values, isBack) => {
    setTransfer(false);
    turn(values, 'in', isBack, false);
  };
  return { refund, transfer, turn, switchTransfer, asRefund };
}
