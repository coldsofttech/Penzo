import Icon from '../../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../../shared/components/ProBadge/ProBadge.jsx';
import { balanceText } from './balance.js';

/** Warns before saving that the rows do not add up. Without Pro, only says the check is there. */
export default function BalanceWarning({ check, currency }) {
  if (check?.status === 'locked') {
    return (
      <p className="import-balance">
        Balance check <ProBadge />
      </p>
    );
  }
  if (check?.status !== 'failed') return null;
  return (
    <p className="import-balance is-failed" role="alert">
      <Icon name="exclamation-triangle" /> Balance check: {balanceText(check, currency)}
    </p>
  );
}
