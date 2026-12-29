import { useMemo, useState } from 'react';
import { runAddonAction } from '../../../api/addons/index.js';
import { formatAmount } from '../../money.js';
import AddonSlot from '../AddonSlot/AddonSlot.jsx';

/**
 * The Show in picker an add-on draws, and what it converted. `items` are amounts to convert and
 * `totals` the filtered list to add up; without the add-on nothing is shown.
 */
export function useShowIn({ page, items, totals = null, balances = false, hidden = false }) {
  const [shown, setShown] = useState(null);
  // Only changes when what is asked does, so the add-on does not ask again and again.
  const asked = JSON.stringify({ page, items, totals, balances, hidden });
  const props = useMemo(
    // The add-on has no sign-in of its own, so it is given the calls to make.
    () => ({
      ...JSON.parse(asked),
      run: runAddonAction,
      format: formatAmount,
      onConverted: setShown,
    }),
    [asked],
  );
  return [<AddonSlot key="show-in" slot="currency-show-in" props={props} />, shown];
}
