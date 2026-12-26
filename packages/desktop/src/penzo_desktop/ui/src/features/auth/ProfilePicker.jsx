import Avatar from '../../shared/components/Avatar/Avatar.jsx';

/** Choose which profile is signing in. */
export default function ProfilePicker({ profiles, selected, onChoose }) {
  return (
    <ul className="picker" aria-label="Profiles">
      {profiles.map((profile) => (
        <li key={profile.id}>
          <button
            type="button"
            aria-pressed={profile.id === selected}
            onClick={() => onChoose(profile.id)}
          >
            <Avatar name={profile.avatar} />
            <span>{profile.name}</span>
            {profile.is_admin && <small>Admin</small>}
          </button>
        </li>
      ))}
    </ul>
  );
}
