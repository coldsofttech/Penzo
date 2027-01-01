import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { TYPE_ICONS, typeLabel } from './types.js';

const QUICK_STARTS = ['current', 'savings', 'cash'];

/** The empty list: the main add button and a shortcut for each common type with room. */
export default function EmptyAccounts({ room, onStart, children }) {
  const types = QUICK_STARTS.filter((type) => Reflect.get(room, type) !== false);
  return (
    <div className="card accounts-empty">
      <EmptyState icon="wallet2">No accounts yet.</EmptyState>
      <p className="muted">Add your first account to start tracking your money.</p>
      {children}
      {types.length > 0 && (
        <>
          <p className="muted quick-starts-label">Or start with</p>
          <div className="quick-starts">
            {types.map((type) => (
              <button key={type} type="button" onClick={() => onStart(type)}>
                <Icon name={TYPE_ICONS.get(type)} /> {typeLabel(type)}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
