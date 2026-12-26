import Icon from '../Icon/Icon.jsx';
import { avatarDetails } from './avatars.js';

/** The picture of a built-in avatar. It is decoration: show the name beside it. */
export default function Avatar({ name }) {
  const [icon] = avatarDetails(name);
  return (
    <span className={`avatar avatar-${name}`} aria-hidden="true">
      <Icon name={icon} />
    </span>
  );
}
