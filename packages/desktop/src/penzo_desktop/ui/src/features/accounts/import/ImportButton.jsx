import Icon from '../../../shared/components/Icon/Icon.jsx';
import { canImport } from './rows.js';

/** The page's main actions, with importing beside them when an account can take a statement. */
export default function ImportButton({ accounts, onClick, children }) {
  return (
    <div className="header-actions">
      {accounts.some(canImport) && (
        <button type="button" onClick={onClick}>
          <Icon name="upload" /> Import statement
        </button>
      )}
      {children}
    </div>
  );
}
