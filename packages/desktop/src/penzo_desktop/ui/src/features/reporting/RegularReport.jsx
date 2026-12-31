import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import RegularSlot from '../../shared/components/RegularSlot/RegularSlot.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { REGULAR_PAYMENTS } from '../../shared/components/UpgradePrompt/messages.js';

/** What the regular payments come to, drawn by their add-on; "Not now" goes back. */
export default function RegularReport({ onClose }) {
  const addon = useAddon('reporting-regular');
  if (addon === null) {
    return (
      <UpgradePrompt title={REGULAR_PAYMENTS.title} onClose={onClose}>
        {REGULAR_PAYMENTS.text}
      </UpgradePrompt>
    );
  }
  return <RegularSlot slot="reporting-regular" fallback={<Skeleton />} />;
}
