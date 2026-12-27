import Dialog from '../../shared/components/Dialog/Dialog.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { PROFILE_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import ConfirmArchive from './ConfirmArchive.jsx';
import ConfirmRemove from './ConfirmRemove.jsx';
import ConfirmReset from './ConfirmReset.jsx';
import TemporaryPassword from './TemporaryPassword.jsx';

/**
 * The popup open over the list or the form. `asking` is `{ kind, profile }` or null, and
 * `issued` is a new `{ name, password }` to show, or null.
 */
export default function ProfileDialogs(props) {
  const { asking, issued, room, onCancel, onDone, onArchive, onRemove, onReset } = props;
  if (issued) return <TemporaryPassword {...issued} onDone={onDone} />;
  if (!asking) return null;
  const { kind, profile } = asking;
  if (kind === 'reset') {
    return (
      <ConfirmReset profile={profile} onCancel={onCancel} onConfirm={() => onReset(profile)} />
    );
  }
  // Restoring takes a place again, so say what is needed rather than be refused.
  if (kind === 'archive' && profile.archived_at && room?.[profile.type] === false) {
    return (
      <Dialog className="upgrade-dialog" label="Penzo Pro" onCancel={onCancel}>
        <UpgradePrompt title={PROFILE_LIMIT.title} onClose={onCancel}>
          {PROFILE_LIMIT.text}
        </UpgradePrompt>
      </Dialog>
    );
  }
  return kind === 'remove' ? (
    <ConfirmRemove profile={profile} onCancel={onCancel} onRemove={() => onRemove(profile)} />
  ) : (
    <ConfirmArchive profile={profile} onCancel={onCancel} onConfirm={() => onArchive(profile)} />
  );
}
