import { show } from '../../../shared/components/DateField/dates.js';
import { formatAmount } from '../../../shared/money.js';
import RefundCard from './RefundCard.jsx';

/** The link between a transfer and its fee entry, followed with `onOpen` from either side. */
export default function FeeLink({ transaction, onOpen }) {
  const { fee_id: fee, fee_of_id: transfer, date, currency } = transaction;
  const cost = transfer ? -transaction.amount_minor : transaction.transfer_fee_minor;
  const amount = cost ? formatAmount(cost, currency) : undefined;
  return (
    <div className="field tx-wide">
      <RefundCard
        title={transfer ? 'Fee of a transfer' : 'FX fee'}
        detail={`${show(date)} · ${transaction.account_name}`}
        amount={amount}
      >
        <button type="button" onClick={() => onOpen(transfer ?? fee)}>
          {transfer ? 'Open transfer' : 'Open fee'}
        </button>
      </RefundCard>
    </div>
  );
}
