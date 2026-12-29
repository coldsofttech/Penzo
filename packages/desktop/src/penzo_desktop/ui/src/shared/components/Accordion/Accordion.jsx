/** A collapsed card: its title opens the fields inside. */
export default function Accordion({ title, className = '', children }) {
  return (
    <details className={`accordion ${className}`.trim()}>
      <summary>{title}</summary>
      <div className="accordion-body">{children}</div>
    </details>
  );
}
