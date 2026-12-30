import { useState } from 'react';
import { runAddonAction } from '../../api/addons/index.js';
import AddonSlot from '../../shared/components/AddonSlot/AddonSlot.jsx';

/**
 * Pro's statement viewer. `onView` is undefined without the add-on, so rows offer nothing, and
 * `viewer` is where the add-on's dialog shows.
 * @param {(...names: string[]) => boolean} unlocked
 */
export function useStatementViewer(unlocked) {
  const [row, setRow] = useState(null);
  const onView = unlocked('statements.open') ? setRow : undefined;
  const viewer = row && (
    <AddonSlot
      key={row.id}
      slot="statement-viewer"
      props={{
        transaction: row,
        open: () => runAddonAction('statements.open', { transaction_id: row.id }),
        onClose: () => setRow(null),
      }}
    />
  );
  return { onView, viewer };
}
