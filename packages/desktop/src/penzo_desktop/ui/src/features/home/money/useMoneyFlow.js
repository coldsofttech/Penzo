import { useEffect, useState } from 'react';
import { getMoney } from '../../../api/transactions/index.js';
import { periodFilters } from '../../transactions/periods.js';

/** Money in and out over a period, broken down by `by`: null while loading or not yet asked. */
export function useMoneyFlow(period, everyone, by, ready) {
  const asked = `${period} ${everyone} ${by}`;
  const [answer, setAnswer] = useState({ asked: null, rows: null, error: '' });
  useEffect(() => {
    if (!ready) return undefined;
    let current = true;
    const { date_from, date_to } = periodFilters(period);
    getMoney({ date_from, date_to, everyone, by }).then(
      (rows) => current && setAnswer({ asked, rows, error: '' }),
      (failed) => current && setAnswer({ asked, rows: null, error: failed.message }),
    );
    return () => {
      current = false;
    };
  }, [asked, period, everyone, by, ready]);
  return answer.asked === asked ? answer : { rows: null, error: '' };
}
