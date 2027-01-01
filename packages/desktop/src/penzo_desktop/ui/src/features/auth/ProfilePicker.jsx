import AdminBadge from '../../shared/components/AdminBadge/AdminBadge.jsx';
import Avatar from '../../shared/components/Avatar/Avatar.jsx';

// Defined once, so React only calls it when the tile appears.
const takeFocus = (node) => node?.focus();

// More than this and tiles get cramped, so each profile gets a row.
const MAX_TILES = 3;

/** A tile for each profile that can sign in, or a row each when there are many. */
export default function ProfilePicker({ profiles, focusId, onChoose }) {
  return (
    <ul className={profiles.length > MAX_TILES ? 'picker rows' : 'picker'} aria-label="Profiles">
      {profiles.map((profile) => (
        <li key={profile.id}>
          <button
            type="button"
            ref={profile.id === focusId ? takeFocus : undefined}
            onClick={() => onChoose(profile.id)}
          >
            <Avatar name={profile.avatar} />
            <span>{profile.name}</span>
            {profile.is_admin && <AdminBadge />}
          </button>
        </li>
      ))}
    </ul>
  );
}
