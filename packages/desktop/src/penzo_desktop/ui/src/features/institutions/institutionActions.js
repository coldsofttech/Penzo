/** What an institution's menu offers. */
export default function institutionActions({ onEdit, onDelete }) {
  return [
    { label: 'Edit', icon: 'pencil', run: onEdit },
    { label: 'Delete', icon: 'trash', danger: true, run: onDelete },
  ];
}
