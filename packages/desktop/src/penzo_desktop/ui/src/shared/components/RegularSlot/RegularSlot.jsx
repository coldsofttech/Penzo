import { useContext, useMemo } from 'react';
import { runAddonAction } from '../../../api/addons/index.js';
import { useAddonActions } from '../../../hooks/useAddonActions.js';
import { useExports } from '../../exports.js';
import { UpgradeContext } from '../../upgrade.js';
import AddonSlot from '../AddonSlot/AddonSlot.jsx';

/**
 * A place the Regular payments add-on draws. `onOpen` is what choosing one of its rows does, and
 * `onCount` is told how many rows a list of missed payments has.
 */
export default function RegularSlot({ slot, fallback, ...passed }) {
  const { onOpen, onBack, pageSize, onCount } = passed;
  const upgrade = useContext(UpgradeContext);
  const onUpgrade = upgrade?.admin ? upgrade.open : undefined;
  // The add-on has its own React, so it cannot read these from Penzo's contexts.
  const exporter = useExports();
  const unlocked = useAddonActions();
  const props = useMemo(
    () => ({
      run: runAddonAction,
      ...{ onOpen, onBack, pageSize, onCount, onUpgrade, exporter, unlocked },
    }),
    [onOpen, onBack, pageSize, onCount, onUpgrade, exporter, unlocked],
  );
  return <AddonSlot slot={slot} props={props} fallback={fallback} />;
}
