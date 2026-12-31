import { useCallback, useEffect, useRef, useState } from 'react';
import { runAddonAction } from '../../api/addons/index.js';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import { RegularLinkDialog } from './RegularLinkDialog.jsx';

const NOTHING = { payments: [], links: {} };

/**
 * Linking a transaction to a regular payment, from its menu. `actionFor` gives the menu entry,
 * or nothing where there is no Pro add-on, or the row cannot be linked. `changed` is anything
 * that alters when the transactions do.
 */
export function useRegularLinks(changed, onError) {
  const addon = useAddon('regular-payments');
  const [known, setKnown] = useState(NOTHING);
  const [linking, setLinking] = useState(null);
  const report = useRef(onError);
  useEffect(() => {
    report.current = onError;
  });

  const load = useCallback(
    () =>
      runAddonAction('regular-payments.links').then(setKnown, (error) => {
        setKnown(NOTHING);
        // Without a licence the server refuses the action (403): there is nothing to offer.
        if (error.status !== 403) report.current(error);
      }),
    [],
  );

  useEffect(() => {
    if (addon) load();
  }, [addon, changed, load]);

  const send = async (id, transaction, linked) => {
    await runAddonAction('regular-payments.link', { id, transaction_id: transaction.id, linked });
    await load();
  };

  /** The account's payments and the one holding the row, or null where it cannot be linked. */
  const choicesFor = (row) => {
    // Only on an account this profile can change, and money in only where it is not a transfer.
    if (!row?.editable || row.fee_of_id) return null;
    const way = row.amount_minor < 0 ? 'out' : 'in';
    if (way === 'in' && row.transfer_id) return null;
    const payments = known.payments.filter(
      (each) => each.account_id === row.account_id && (each.direction ?? 'out') === way,
    );
    if (!payments.length) return null;
    return { payments, holder: payments.find((each) => each.id === known.links[row.id]) };
  };

  /** Links the row to the payment `id`, or takes it off its payment when `id` is empty. */
  const move = async (row, id) => {
    const holder = known.links[row.id];
    if (id) await send(id, row, true);
    else if (holder) await send(holder, row, false);
  };

  const actionFor = (row) => {
    const choices = choicesFor(row);
    if (!choices) return null;
    const { payments, holder } = choices;
    if (holder) {
      return {
        label: `Unlink from ${holder.name}`,
        icon: 'x-circle',
        run: () => move(row, '').catch(onError),
      };
    }
    return {
      label: 'Link to regular payment',
      icon: 'arrow-repeat',
      run: () => setLinking({ row, payments }),
    };
  };

  const dialog = linking && (
    <RegularLinkDialog
      payments={linking.payments}
      onLink={async (id) => {
        await send(id, linking.row, true);
        setLinking(null);
      }}
      onCancel={() => setLinking(null)}
    />
  );
  return { actionFor, choicesFor, move, dialog };
}
