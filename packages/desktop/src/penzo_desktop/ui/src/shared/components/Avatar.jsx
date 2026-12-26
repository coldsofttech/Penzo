const PICTURES = new Map([
  ['fox', '🦊'],
  ['owl', '🦉'],
  ['bear', '🐻'],
  ['cat', '🐱'],
  ['dog', '🐶'],
  ['panda', '🐼'],
  ['rabbit', '🐰'],
  ['turtle', '🐢'],
  ['penguin', '🐧'],
  ['lion', '🦁'],
  ['koala', '🐨'],
  ['whale', '🐳'],
]);

/** The picture of a built-in avatar. It is decoration: show the name beside it. */
export default function Avatar({ name }) {
  return (
    <span className={`avatar avatar-${name}`} aria-hidden="true">
      {PICTURES.get(name) ?? '🙂'}
    </span>
  );
}
