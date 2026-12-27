import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import AdminBadge from '../../shared/components/AdminBadge/AdminBadge.jsx';
import Avatar from '../../shared/components/Avatar/Avatar.jsx';
import profileActions from './profileActions.js';

/** One profile as a card, laid out like an account's, with its actions. */
export default function ProfileCard({ profile, values, isAdmin, ...on }) {
  const actions = profileActions(profile, isAdmin, on);
  return (
    <li className={`account${profile.archived_at ? ' account--closed' : ''}`}>
      {/* Covers the card, under the menu. */}
      <button
        type="button"
        className="account-cover"
        aria-label={`View ${values.name}`}
        onClick={on.onView}
      />
      <Avatar name={profile.avatar} />
      <div className="account-text">
        <strong>
          {values.name} {isAdmin && <AdminBadge />}
        </strong>
        <small>{values.type}</small>
      </div>
      <div className="account-tags">
        <span className="tag">{values.status}</span>
      </div>
      {actions.length > 0 && <ActionsMenu label={`Actions for ${values.name}`} actions={actions} />}
    </li>
  );
}
