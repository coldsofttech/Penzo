import Icon from '../../shared/components/Icon/Icon.jsx';
import SegmentedToggle from '../../shared/components/SegmentedToggle/SegmentedToggle.jsx';

const DIRECTIONS = [
  ['out', 'Money out'],
  ['in', 'Money in'],
];

function Switch({ label, icon, checked, onChange }) {
  return (
    <label className="tx-refund">
      <input
        type="checkbox"
        checked={checked}
        onChange={(event) => onChange(event.target.checked)}
      />
      <Icon name={checked ? 'check-lg' : icon} />
      {label}
    </label>
  );
}

/** Which way the money went, and whether it is a refund or a transfer. */
export default function TransactionKind(props) {
  const { locked, direction, refund, transfer, canTransfer } = props;
  const { onDirection, onRefund, onTransfer } = props;
  return (
    <div className="tx-wide tx-direction">
      {!locked && (
        <SegmentedToggle
          label="Direction"
          options={DIRECTIONS}
          value={direction}
          onChange={onDirection}
        />
      )}
      {!locked && direction === 'in' && (
        <Switch label="Refund" icon="arrow-return-left" checked={refund} onChange={onRefund} />
      )}
      {canTransfer && (
        <Switch label="Transfer" icon="arrow-left-right" checked={transfer} onChange={onTransfer} />
      )}
    </div>
  );
}
