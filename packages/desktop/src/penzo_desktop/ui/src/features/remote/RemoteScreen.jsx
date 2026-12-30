import { runAddonAction } from '../../api/addons/index.js';
import AddonSlot from '../../shared/components/AddonSlot/AddonSlot.jsx';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { REMOTE } from '../../shared/components/UpgradePrompt/messages.js';

// What the add-on's page may call. It is the same for every render.
const PROPS = { action: runAddonAction };

/** Where Pro's Remote page shows. Without the add-on it offers Pro. */
export default function RemoteScreen({ onBack }) {
  const addon = useAddon('remote');
  // Shown until the add-on has drawn the page, or in its place without one.
  const waiting = (
    <>
      <PageHeader icon="phone" title="Remote" summary="Use Penzo from your other devices" />
      {addon === null ? (
        <UpgradePrompt title={REMOTE.title} onClose={onBack}>
          {REMOTE.text}
        </UpgradePrompt>
      ) : (
        <Skeleton />
      )}
    </>
  );
  return <AddonSlot slot="remote" props={PROPS} fallback={waiting} />;
}
