import Avatar from '../../shared/components/Avatar/Avatar.jsx';

export default function AvatarChoice({ avatars, value, onChange }) {
  return (
    <fieldset>
      <legend>Avatar</legend>
      {avatars.map((avatar) => (
        <label key={avatar} className="choice">
          <input
            type="radio"
            name="avatar"
            value={avatar}
            checked={value === avatar}
            onChange={() => onChange(avatar)}
          />
          <Avatar name={avatar} />
          <span className="visually-hidden">{avatar}</span>
        </label>
      ))}
    </fieldset>
  );
}
