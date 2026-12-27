import { canEdit } from './details.js';

/**
 * What the admin can do with a profile. The admin's own can only be edited.
 *
 * @param {object} profile
 * @param {boolean} isAdmin whether this is the admin's own profile
 * @param {object} on `onEdit`, `onReset`, `onArchive`, `onRestore` and `onRemove`
 */
export default function profileActions(profile, isAdmin, on) {
  const archived = Boolean(profile.archived_at);
  const others = [
    !archived && { label: 'Reset password', icon: 'key', run: on.onReset },
    archived
      ? { label: 'Restore', icon: 'arrow-counterclockwise', run: on.onRestore }
      : { label: 'Archive', icon: 'archive', danger: true, run: on.onArchive },
    { label: 'Delete', icon: 'trash', danger: true, run: on.onRemove },
  ];
  return [
    canEdit(profile) && { label: 'Edit', icon: 'pencil', run: on.onEdit },
    ...(isAdmin ? [] : others),
  ].filter(Boolean);
}
