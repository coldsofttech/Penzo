import Icon from '../../shared/components/Icon/Icon.jsx';
import { canEdit } from './details.js';
import ProfileForm from './ProfileForm.jsx';

/** What a viewed profile offers: restore an archived one, else edit it. */
function ViewAction({ profile, onEdit, onRestore }) {
  const archived = Boolean(profile.archived_at);
  if (!archived && !canEdit(profile)) return null;
  return (
    <button type="button" className="button-primary" onClick={archived ? onRestore : onEdit}>
      <Icon name={archived ? 'arrow-counterclockwise' : 'pencil'} /> {archived ? 'Restore' : 'Edit'}
    </button>
  );
}

/** A profile being viewed, edited or added. The admin's own cannot be archived or deleted. */
export default function ProfilePanel({ task, isAdmin, on, ...form }) {
  const { mode, profile } = task;
  const viewing = mode === 'view';
  return (
    <div className="account-panel">
      <ProfileForm
        // A new form for each mode, so the Edit button never turns into Save mid-click.
        key={mode}
        {...form}
        profile={profile}
        viewing={viewing}
        onCancel={on.onCancel}
        footer={
          viewing ? (
            <ViewAction profile={profile} onEdit={on.onEdit} onRestore={on.onRestore} />
          ) : undefined
        }
        aside={
          mode === 'edit' &&
          !isAdmin && (
            <div className="form-aside">
              <button type="button" className="button-caution" onClick={on.onArchive}>
                Archive
              </button>
              <button type="button" className="button-destroy" onClick={on.onRemove}>
                Delete
              </button>
            </div>
          )
        }
      />
    </div>
  );
}
