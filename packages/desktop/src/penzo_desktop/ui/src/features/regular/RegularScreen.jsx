import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import RegularSlot from '../../shared/components/RegularSlot/RegularSlot.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { REGULAR_PAYMENTS } from '../../shared/components/UpgradePrompt/messages.js';

const HEADER = (
  <PageHeader icon="arrow-repeat" title="Regular payments" summary="Subscriptions and bills" />
);

/** The regular payments page, which the Pro add-on draws. Without it, what Pro adds here. */
export default function RegularScreen({ onBack, pageSize }) {
  const addon = useAddon('regular-payments');
  if (addon === null) {
    return (
      <>
        {HEADER}
        <Skeleton />
        <UpgradePrompt title={REGULAR_PAYMENTS.title} onClose={onBack}>
          {REGULAR_PAYMENTS.text}
        </UpgradePrompt>
      </>
    );
  }
  const waiting = (
    <>
      {HEADER}
      <Skeleton />
    </>
  );
  return addon ? (
    <RegularSlot slot="regular-payments" {...{ onBack, pageSize }} fallback={waiting} />
  ) : (
    waiting
  );
}
