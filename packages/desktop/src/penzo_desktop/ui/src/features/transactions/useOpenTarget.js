import { useEffect, useRef } from 'react';

/** The filters that bring a transaction asked for into the list. */
export const targetFilters = ({ accountId, date }) => ({
  account_id: accountId,
  date_from: date,
  date_to: date,
});

/** Opens the transaction asked for, once, when it is listed and can be changed. */
export function useOpenTarget(data, target, open) {
  const done = useRef(false);
  useEffect(() => {
    if (done.current || !data || !target) return;
    done.current = true;
    const found = data.items.find((each) => each.id === target.transactionId);
    if (found?.editable) open(found);
  }, [data, target, open]);
}
