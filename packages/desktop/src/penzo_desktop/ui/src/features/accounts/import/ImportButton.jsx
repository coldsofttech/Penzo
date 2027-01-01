import Icon from '../../../shared/components/Icon/Icon.jsx';
import { canImport } from './rows.js';
import { shortcutProps } from '../../../shared/shortcuts/shortcuts.js';

/** The page's main actions, with importing beside them when an account can take a statement. */
export default function ImportButton({ accounts, onClick, children }) {
  return (
    <div className="header-actions">
      {accounts.some(canImport) && (
        <button type="button" {...shortcutProps('import')} onClick={onClick}>
          <Icon name="upload" /> Import statement
        </button>
      )}
      {children}
    </div>
  );
}
