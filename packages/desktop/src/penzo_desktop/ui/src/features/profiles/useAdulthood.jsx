import { useState } from 'react';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import { ageOn } from '../../shared/components/DateField/dates.js';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { ADULT_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';

/**
 * Stands between saving a junior who is now 18 and the change itself: with an adult place free it
 * asks first, and with none it says Pro is needed. `save(details)` returns what `onSave` does,
 * or nothing while it waits; `notice` is the popup or message to show.
 */
export function useAdulthood({ profile, room, onSave, action }) {
  // null, 'full', or the details waiting for a yes.
  const [state, setState] = useState(null);
  const close = () => setState(null);

  const save = (details) => {
    if (profile?.type !== 'junior' || ageOn(details.date_of_birth) < 18) return onSave(details);
    setState(room?.adult === false ? 'full' : details);
    return undefined;
  };

  let notice = null;
  if (state === 'full') {
    notice = (
      <UpgradePrompt title={ADULT_LIMIT.title} onClose={close}>
        {ADULT_LIMIT.text}
      </UpgradePrompt>
    );
  } else if (state) {
    notice = (
      <ConfirmDialog
        title={`Make ${profile.name} an adult`}
        icon="person-check"
        tone="accent"
        confirmLabel="Make adult"
        onCancel={close}
        onConfirm={() => {
          close();
          action.run(() => onSave({ ...state, become_adult: true }));
        }}
      >
        <p>{profile.name} is 18 or over. Saving makes this an adult profile.</p>
      </ConfirmDialog>
    );
  }

  return { save, notice };
}
