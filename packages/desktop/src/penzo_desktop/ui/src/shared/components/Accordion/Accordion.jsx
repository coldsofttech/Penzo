import { useState } from 'react';

/**
 * A collapsed card: its title opens the fields inside. `open` is how it starts.
 * Of the cards with the same `name`, only one is open at a time.
 */
export default function Accordion({ title, className = '', open = false, name, children }) {
  // Kept from the first render, so typing inside never closes or reopens the card.
  const [initial] = useState(open);
  return (
    <details className={`accordion ${className}`.trim()} open={initial} name={name}>
      <summary>{title}</summary>
      <div className="accordion-body">{children}</div>
    </details>
  );
}
