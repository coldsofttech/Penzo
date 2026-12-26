import { useState } from 'react';
import Avatar from '../../shared/components/Avatar.jsx';

/** One profile in the manage list, with its actions. Removing asks for a second click. */
export default function ProfileRow({ profile, onEdit, onArchive, onRestore, onRemove }) {
  const [removing, setRemoving] = useState(false);
  const archived = Boolean(profile.archived_at);
  const { name } = profile;

  return (
    <li>
      <Avatar name={profile.avatar} /> {name}
      {archived && <small> Archived</small>}
      {profile.read_only && <small> Read-only</small>}{' '}
      {!archived && !profile.read_only && (
        <button type="button" onClick={onEdit} aria-label={`Edit ${name}`}>
          Edit
        </button>
      )}
      <button
        type="button"
        onClick={archived ? onRestore : onArchive}
        aria-label={`${archived ? 'Restore' : 'Archive'} ${name}`}
      >
        {archived ? 'Restore' : 'Archive'}
      </button>
      <button
        type="button"
        onClick={() => (removing ? onRemove() : setRemoving(true))}
        aria-label={removing ? `Confirm removing ${name}` : `Remove ${name}`}
      >
        {removing ? 'Confirm remove' : 'Remove'}
      </button>
    </li>
  );
}
