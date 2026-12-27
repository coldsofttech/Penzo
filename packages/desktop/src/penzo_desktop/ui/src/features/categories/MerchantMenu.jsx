import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { canChange } from './options.js';

/** A merchant's actions menu. Those Penzo ships cannot be removed. */
export default function MerchantMenu({ merchant, admin, onEdit, onRemove }) {
  if (!canChange(merchant, admin)) return null;
  const actions = [{ label: 'Edit', icon: 'pencil', run: () => onEdit(merchant) }];
  if (!merchant.system) {
    actions.push({ label: 'Remove', icon: 'trash', danger: true, run: () => onRemove(merchant) });
  }
  return <ActionsMenu label={`Actions for ${merchant.name}`} actions={actions} />;
}
