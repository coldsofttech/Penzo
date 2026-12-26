const POINTS = [
  ['bi-people', 'A profile for everyone', 'Each person signs in with their own password.'],
  ['bi-shield-lock', 'Private by design', 'Penzo runs on your own computer.'],
  ['bi-key', 'Never locked out', 'A recovery key resets a forgotten password.'],
];

/** What Penzo is, shown beside the profile picker. */
export default function PenzoIntro() {
  return (
    <section className="intro" aria-labelledby="intro-title">
      <img className="intro-logo" src={`${import.meta.env.BASE_URL}logo.svg`} alt="" />
      <h2 id="intro-title">Your family&apos;s money, in one private place</h2>
      <p>
        Penzo is a home for your family&apos;s money. It keeps amounts exact across currencies, and
        each family&apos;s data is encrypted on your computer.
      </p>
      <ul>
        {POINTS.map(([icon, title, text]) => (
          <li key={title}>
            <i className={`bi ${icon}`} aria-hidden="true" />
            <div>
              <strong>{title}</strong>
              <span>{text}</span>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
