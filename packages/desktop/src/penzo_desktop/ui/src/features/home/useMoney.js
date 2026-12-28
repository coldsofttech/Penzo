import { useContext } from 'react';
import { formatAmount } from '../../shared/money.js';
import { RevealContext } from '../../shared/privacy.js';

const HIDDEN = '••••';

/** Formats amounts, hiding them until details are shown. */
export function useMoney() {
  const revealed = useContext(RevealContext);
  return (minor, currency) => (revealed ? formatAmount(minor, currency) : HIDDEN);
}
