// How each kind of notification looks and where acting on it leads.
const KINDS = new Map([
  ['approval', { type: 'Approval', icon: 'bank', action: { label: 'Review', view: 'pending' } }],
]);

/** A notification from the server, ready to show. A resolved one has nothing left to do. */
export function described(notification) {
  const kind = KINDS.get(notification.kind) ?? { type: 'Notice', icon: 'bell' };
  return { ...notification, ...kind, action: notification.resolved ? undefined : kind.action };
}
