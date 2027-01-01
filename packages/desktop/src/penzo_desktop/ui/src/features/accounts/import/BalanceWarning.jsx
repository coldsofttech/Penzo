import Icon from '../../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../../shared/components/ProBadge/ProBadge.jsx';
import { balanceText } from './balance.js';

const CARDS = new Map([
  ['locked', { tone: 'locked', icon: 'shield-check' }],
  ['passed', { tone: 'passed', icon: 'check-circle', text: 'The balances add up.' }],
  ['failed', { tone: 'failed', icon: 'exclamation-triangle' }],
  ['incomplete', { tone: 'unknown', icon: 'info-circle' }],
]);
// Any other answer means the file has nothing to check against.
const NO_BALANCE = {
  tone: 'unknown',
  icon: 'info-circle',
  text: 'This statement has no balance to check.',
};
const LOCKED_TEXT = 'Checks every row against the running balance in your statement.';

/** Says before saving whether the rows add up. Without Pro, only what the check does. */
export default function BalanceWarning({ check, currency }) {
  if (!check) return null;
  const { tone, icon, text } = CARDS.get(check.status) ?? NO_BALANCE;
  const locked = check.status === 'locked';
  return (
    <div
      className={`balance-card balance-card--${tone}`}
      role={tone === 'failed' ? 'alert' : 'status'}
    >
      <span className="balance-card-icon">
        <Icon name={icon} />
      </span>
      <div>
        <p className="balance-card-title">Balance check {locked && <ProBadge />}</p>
        <p>{locked ? LOCKED_TEXT : (text ?? balanceText(check, currency))}</p>
      </div>
    </div>
  );
}
