import Avatar from './Avatar.jsx';
import { avatarDetails } from './avatars.js';

export default function AvatarChoice({ avatars, value, onChange }) {
  return (
    <fieldset>
      <legend>Avatar</legend>
      {avatars.map((avatar) => {
        const [, label] = avatarDetails(avatar);
        return (
          <label key={avatar} className="choice" title={label}>
            <input
              type="radio"
              name="avatar"
              value={avatar}
              checked={value === avatar}
              onChange={() => onChange(avatar)}
            />
            <Avatar name={avatar} />
            <span className="visually-hidden">{label}</span>
          </label>
        );
      })}
    </fieldset>
  );
}
