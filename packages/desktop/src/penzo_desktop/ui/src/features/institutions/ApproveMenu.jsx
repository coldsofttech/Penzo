import Dropdown from '../../shared/components/Dropdown/Dropdown.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { INSTITUTION_KINDS, kindIcon } from './types.js';

/** Approve, after saying which kind the name is: picking one adds it. */
export default function ApproveMenu({ name, onApprove }) {
  return (
    <Dropdown
      label="Approve"
      icon="check-lg"
      className="button-primary"
      aria-label={`Approve ${name}`}
    >
      {(onKeyDown) => (
        <ul className="dropdown-list approve-menu" aria-label="Approve as">
          {INSTITUTION_KINDS.map((kind) => (
            <li key={kind.value}>
              <button
                type="button"
                onKeyDown={onKeyDown}
                // Keeps focus inside, so the list is still there to be clicked.
                onMouseDown={(event) => event.preventDefault()}
                onClick={() => onApprove(kind.value)}
              >
                <Icon name={kindIcon(kind.value)} /> {kind.label}
              </button>
            </li>
          ))}
        </ul>
      )}
    </Dropdown>
  );
}
