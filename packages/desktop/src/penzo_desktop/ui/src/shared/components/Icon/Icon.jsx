/** A Bootstrap icon. It is decoration: give the control around it a name. */
export default function Icon({ name }) {
  return <i className={`bi bi-${name}`} aria-hidden="true" />;
}
