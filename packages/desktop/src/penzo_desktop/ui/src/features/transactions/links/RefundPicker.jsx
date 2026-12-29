import { useState } from 'react';
import Dialog from '../../../shared/components/Dialog/Dialog.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Field from '../../../shared/components/Field/Field.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import { useAnswer } from '../../home/useAnswer.js';
import PaymentTable from './PaymentTable.jsx';

// The most the server returns.
const MOST = 50;

/**
 * The payments that money received could be a refund of. `load(search)` fetches them and
 * `onChoose(payment)` takes the one picked.
 */
export default function RefundPicker({ load, onChoose, onClose, busy, failure }) {
  const [search, setSearch] = useState('');
  const { data, error } = useAnswer(search, () => load(search));
  const failed = error || failure;
  return (
    <Dialog
      className="card confirm review-dialog refund-picker"
      label="Link to a payment"
      onCancel={onClose}
    >
      <div className="confirm-header">
        <div>
          <h2>Link to a payment</h2>
        </div>
      </div>
      <div className="confirm-body">
        {failed && <ErrorBanner message={failed} />}
        {data && !data.available ? (
          <p>Linking refunds needs Pro.</p>
        ) : (
          <>
            <Field label="Search" value={search} onChange={setSearch} />
            {!data && !error && <Skeleton />}
            {data?.items.length === 0 && <p className="muted">No payment can take this refund.</p>}
            {data?.items.length > 0 && (
              <PaymentTable key={search} payments={data.items} busy={busy} onChoose={onChoose} />
            )}
            {data?.items.length === MOST && (
              <p className="muted">These are the newest {MOST}. Search to find older ones.</p>
            )}
          </>
        )}
      </div>
      <div className="confirm-footer">
        <button type="button" onClick={onClose}>
          Close
        </button>
      </div>
    </Dialog>
  );
}
