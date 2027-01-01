import { useState } from 'react';
import EmptyState from '../../../shared/components/EmptyState/EmptyState.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import ReviewDialog from '../../transactions/links/ReviewDialog.jsx';
import { waiting } from '../../transactions/links/SuggestionBanner.jsx';
import { useSuggestions } from '../../transactions/links/useSuggestions.js';
import SizedWidget from '../SizedWidget.jsx';
import { useMoney } from '../useMoney.js';

/** How many suggested transfers are waiting; choosing it opens them. */
export default function ReviewWidget({ settings, onChange }) {
  const { data, error, reload } = useSuggestions();
  const [open, setOpen] = useState(false);
  // Amounts stay masked on the home page until details are shown.
  const money = useMoney();
  let body;
  if (error) body = <ErrorBanner message={error} />;
  else if (!data) body = <Skeleton />;
  else if (!data.available) {
    body = <EmptyState icon="shuffle">Transfer suggestions need Pro.</EmptyState>;
  } else if (!data.items.length) {
    body = <EmptyState icon="check-circle">No transfers to review.</EmptyState>;
  } else {
    body = (
      <button type="button" className="notice-count" onClick={() => setOpen(true)}>
        <strong>{waiting(data.items.length)}</strong> to review
      </button>
    );
  }
  return (
    <SizedWidget icon="shuffle" title="Transfers to review" {...{ settings, onChange }}>
      {body}
      {open && (
        <ReviewDialog
          {...{ money }}
          items={data.items}
          onChanged={reload}
          onClose={() => setOpen(false)}
        />
      )}
    </SizedWidget>
  );
}
