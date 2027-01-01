import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import { categoryActions } from './categoryActions.js';

/** A category's actions menu, if the profile may do anything with it. */
export default function CategoryMenu({ category, ...on }) {
  const actions = categoryActions(category, on);
  if (!actions.length) return null;
  return <ActionsMenu label={`Actions for ${category.name}`} actions={actions} />;
}
