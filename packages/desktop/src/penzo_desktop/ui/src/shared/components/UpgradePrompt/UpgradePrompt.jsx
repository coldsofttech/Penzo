import { useContext } from 'react';
import { UpgradeContext } from '../../upgrade.js';

/** Says a plan limit is reached, in place of the form that would be refused. */
export default function UpgradePrompt({ title, children, onClose }) {
  const upgrade = useContext(UpgradeContext);

  return (
    <div className="upgrade" role="alert">
      <small>PENZO PRO</small>
      <h3>{title}</h3>
      <p>{children}</p>
      {upgrade && !upgrade.admin && <p>Ask your Admin about Pro.</p>}
      <div className="upgrade-actions">
        {upgrade?.admin && (
          <button type="button" className="upgrade-see" onClick={upgrade.open}>
            See Pro
          </button>
        )}
        {onClose && (
          <button type="button" onClick={onClose}>
            Not now
          </button>
        )}
      </div>
    </div>
  );
}
