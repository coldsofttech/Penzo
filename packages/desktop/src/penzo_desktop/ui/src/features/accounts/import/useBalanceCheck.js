import { useEffect, useState } from 'react';
import { checkBalances } from '../../../api/importers/index.js';
import { toSave } from './rows.js';

// Long enough that typing an amount does not send a request for each key.
const DELAY_MS = 300;

/** The running-balance check of the rows as edited, or null until it is known. */
export function useBalanceCheck(rows, staged) {
  const [check, setCheck] = useState(null);
  const { exponent } = staged;
  const invert = Boolean(staged.mapping?.invert);
  useEffect(() => {
    let outdated = false;
    const timer = setTimeout(async () => {
      let next = null;
      try {
        next = await checkBalances({ rows: toSave(rows, exponent), invert });
      } catch {
        // Saving checks again, so a failure here only hides the early warning.
      }
      if (!outdated) setCheck(next ?? null);
    }, DELAY_MS);
    return () => {
      outdated = true;
      clearTimeout(timer);
    };
  }, [rows, exponent, invert]);
  return check;
}
