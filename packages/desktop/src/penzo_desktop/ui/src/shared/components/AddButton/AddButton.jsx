import Icon from '../Icon/Icon.jsx';
import ProBadge from '../ProBadge/ProBadge.jsx';
import { shortcutProps } from '../../shortcuts/shortcuts.js';

/** A page's main "Add" action. `pro` marks that the plan's limit is reached. */
export function AddButton({ pro, onClick, children }) {
  return (
    <button type="button" className="button-primary" {...shortcutProps('add')} onClick={onClick}>
      <Icon name="plus-lg" /> {children}
      {pro && <ProBadge />}
    </button>
  );
}
