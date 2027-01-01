import { useState } from 'react';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import ReviewDialog from './ReviewDialog.jsx';
import { useSuggestions } from './useSuggestions.js';

export const waiting = (count) => `${count} possible transfer${count === 1 ? '' : 's'}`;

/** How many suggested transfers wait, opening the list of them. Nothing when there are none. */
export default function SuggestionBanner({ onChanged }) {
  const { data, reload } = useSuggestions();
  const [open, setOpen] = useState(false);
  const count = data?.items.length ?? 0;
  if (!count && !open) return null;
  return (
    <>
      {count > 0 && (
        <button type="button" className="approvals-pill" onClick={() => setOpen(true)}>
          <span className="approvals-count">{count}</span>{' '}
          {count === 1 ? 'possible transfer' : 'possible transfers'} to review
          <Icon name="chevron-right" />
        </button>
      )}
      {open && (
        <ReviewDialog
          items={data.items}
          onClose={() => setOpen(false)}
          onChanged={() => {
            reload();
            onChanged();
          }}
        />
      )}
    </>
  );
}
