import { useState } from 'react';

/** Says a plan limit is reached, in place of the form that would be refused. */
export default function UpgradePrompt({ title, children, onClose }) {
  const [asked, setAsked] = useState(false);

  return (
    <div className="upgrade" role="alert">
      <small>PENZO PRO</small>
      <h3>{title}</h3>
      <p>{children}</p>
      <div className="upgrade-actions">
        {/* Only the label changes, so the banner keeps its size. */}
        <button
          type="button"
          className="upgrade-see"
          disabled={asked}
          onClick={() => setAsked(true)}
        >
          {asked ? 'Coming soon' : 'See Pro'}
        </button>
        <button type="button" onClick={onClose}>
          Not now
        </button>
      </div>
    </div>
  );
}
