import { useState } from 'react';

/** The payment picked for new money, dropped once the account, amount or date changes. */
export function useNewRefund({ account_id, amount, date, own_currency }) {
  const key = JSON.stringify([account_id, amount, date, own_currency]);
  const [pick, setPick] = useState(null);
  const payment = pick?.key === key ? pick.payment : null;
  return [payment, (chosen) => setPick(chosen && { key, payment: chosen })];
}
