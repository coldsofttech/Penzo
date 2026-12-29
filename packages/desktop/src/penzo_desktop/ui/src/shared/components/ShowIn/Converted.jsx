import { useContext } from 'react';
import { formatAmount } from '../../money.js';
import { ConvertedContext } from './ConvertedContext.js';

/** An amount in the currency chosen under Show in, beneath the original. */
export default function Converted({ id, currency }) {
  const shown = useContext(ConvertedContext);
  if (!shown || shown.target === currency) return null;
  const found = shown.converted[id];
  if (!found && !shown.missing.includes(currency)) return null;
  return (
    <small className="converted muted">
      {found ? `≈ ${formatAmount(found.amount_minor, shown.target)}` : `No ${shown.target} rate`}
    </small>
  );
}
