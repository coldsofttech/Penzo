import { useState } from 'react';
import {
  archiveProfile,
  createProfile,
  removeProfile,
  unarchiveProfile,
  updateProfile,
} from '../../api/profiles.js';
import ProfileForm from './ProfileForm.jsx';
import ProfileRow from './ProfileRow.jsx';

export default function ManageProfiles({ data, change, load, taxRegion, onDone }) {
  // null: the list. 'new': adding. Otherwise the profile being edited.
  const [editing, setEditing] = useState(null);

  if (editing) {
    const profile = editing === 'new' ? undefined : editing;
    const save = async (details) => {
      await (profile ? updateProfile(profile.id, details) : createProfile(details));
      await load();
      setEditing(null);
    };
    return (
      <>
        <ProfileForm profile={profile} avatars={data.avatars} taxRegion={taxRegion} onSave={save} />
        <button type="button" onClick={() => setEditing(null)}>
          Cancel
        </button>
      </>
    );
  }

  return (
    <>
      <h2>Manage profiles</h2>
      <ul>
        {data.profiles.map((profile) => (
          <ProfileRow
            key={profile.id}
            profile={profile}
            onEdit={() => setEditing(profile)}
            onArchive={() => change(() => archiveProfile(profile.id))}
            onRestore={() => change(() => unarchiveProfile(profile.id))}
            onRemove={() => change(() => removeProfile(profile.id))}
          />
        ))}
      </ul>
      <button type="button" onClick={() => setEditing('new')}>
        Add a profile
      </button>
      <button type="button" onClick={onDone}>
        Done
      </button>
    </>
  );
}
