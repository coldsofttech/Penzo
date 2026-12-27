/** What an account's menu offers: nothing for another profile's. */
export default function accountActions(account, { onEdit, onClose, onReopen, onDelete }) {
  if (account.own === false) return [];
  const closed = Boolean(account.closed_at);
  return [
    !closed && !account.read_only && { label: 'Edit', icon: 'pencil', run: onEdit },
    closed
      ? { label: 'Reopen', icon: 'arrow-counterclockwise', run: onReopen }
      : { label: 'Close', icon: 'archive', danger: true, run: onClose },
    { label: 'Delete', icon: 'trash', danger: true, run: onDelete },
  ].filter(Boolean);
}
