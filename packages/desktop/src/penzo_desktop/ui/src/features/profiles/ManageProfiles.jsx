import { useState } from 'react';
import {
  archiveProfile,
  createProfile,
  removeProfile,
  resetPassword,
  unarchiveProfile,
  updateProfile,
} from '../../api/profiles/index.js';
import { countProfileAccounts } from '../../api/accounts/index.js';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { PROFILE_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import ProfileForm from './ProfileForm.jsx';
import ProfileRow from './ProfileRow.jsx';
import RemoveProfile from './RemoveProfile.jsx';
import TemporaryPassword from './TemporaryPassword.jsx';

/** The admin's list of every profile. */
export default function ManageProfiles({ data, change, load, taxRegion, adminId }) {
  // null: the list. 'new': adding. Otherwise the profile being edited.
  const [editing, setEditing] = useState(null);
  const [issued, setIssued] = useState(null);
  // Set while asking what happens to the accounts of a profile being removed.
  const [leaving, setLeaving] = useState(null);

  if (issued) {
    return <TemporaryPassword {...issued} onDone={() => setIssued(null)} />;
  }

  if (leaving) {
    const others = data.profiles.filter((p) => p.id !== leaving.profile.id && !p.archived_at);
    return (
      <RemoveProfile
        {...leaving}
        others={others}
        onCancel={() => setLeaving(null)}
        onRemove={(accounts) => {
          setLeaving(null);
          change(() => removeProfile(leaving.profile.id, accounts));
        }}
      />
    );
  }

  const full = !data.room.adult && !data.room.junior;

  if (editing === 'new' && full) {
    return (
      <UpgradePrompt title={PROFILE_LIMIT.title} onClose={() => setEditing(null)}>
        {PROFILE_LIMIT.text}
      </UpgradePrompt>
    );
  }

  if (editing) {
    const profile = editing === 'new' ? undefined : editing;
    const save = async (details) => {
      if (profile) {
        await updateProfile(profile.id, details);
      } else {
        const added = await createProfile(details);
        setIssued({ name: added.name, password: added.temporary_password });
      }
      await load();
      setEditing(null);
    };
    return (
      <>
        <ProfileForm
          profile={profile}
          avatars={data.avatars}
          room={data.room}
          taxRegion={taxRegion}
          onSave={save}
        />
        <button type="button" onClick={() => setEditing(null)}>
          Cancel
        </button>
      </>
    );
  }

  const reset = (profile) =>
    change(async () => {
      const answer = await resetPassword(profile.id);
      setIssued({ name: profile.name, password: answer.temporary_password });
    });

  const remove = (profile) =>
    change(async () => {
      const { accounts: count } = await countProfileAccounts(profile.id);
      if (count) setLeaving({ profile, count });
      else await removeProfile(profile.id);
    });

  return (
    <>
      <h2>Manage profiles</h2>
      <ul className="profile-list">
        {data.profiles.map((profile) => (
          <ProfileRow
            key={profile.id}
            profile={profile}
            isAdmin={profile.id === adminId}
            onEdit={() => setEditing(profile)}
            onReset={() => reset(profile)}
            onArchive={() => change(() => archiveProfile(profile.id))}
            onRestore={() => change(() => unarchiveProfile(profile.id))}
            onRemove={() => remove(profile)}
          />
        ))}
      </ul>
      <button type="button" onClick={() => setEditing('new')}>
        Add a profile
        {full && <ProBadge />}
      </button>
    </>
  );
}
