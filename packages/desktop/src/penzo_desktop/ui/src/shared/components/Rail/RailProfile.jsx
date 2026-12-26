import Avatar from '../Avatar/Avatar.jsx';

/** Who is signed in: their avatar, with their name when the menu is expanded. */
export default function RailProfile({ profile, expanded }) {
  return (
    <div
      className="rail-profile"
      role="group"
      aria-label={`Signed in as ${profile.name}`}
      title={expanded ? undefined : profile.name}
    >
      <Avatar name={profile.avatar} />
      {expanded && <span>{profile.name}</span>}
    </div>
  );
}
