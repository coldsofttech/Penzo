import Avatar from '../../shared/components/Avatar.jsx';

/** Choose who is using the app. There is no PIN. */
export default function ProfilePicker({ profiles, onChoose }) {
  return (
    <ul className="picker">
      {profiles.map((profile) => (
        <li key={profile.id}>
          <button type="button" onClick={() => onChoose(profile)}>
            <Avatar name={profile.avatar} />
            <span>{profile.name}</span>
            {profile.read_only && <small>Read-only</small>}
          </button>
        </li>
      ))}
    </ul>
  );
}
