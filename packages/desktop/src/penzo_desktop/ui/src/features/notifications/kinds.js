// How each kind of notification looks and where acting on it leads.
const KINDS = new Map([
  ['export', { type: 'Export', icon: 'download' }],
  ['approval', { type: 'Approval', icon: 'bank', action: { label: 'Review', view: 'pending' } }],
  [
    'category_approval',
    { type: 'Approval', icon: 'tags', action: { label: 'Review', view: 'category-pending' } },
  ],
  [
    'rule_approval',
    { type: 'Approval', icon: 'funnel', action: { label: 'Review', view: 'rule-pending' } },
  ],
  [
    'merchant_approval',
    { type: 'Approval', icon: 'shop', action: { label: 'Review', view: 'merchant-pending' } },
  ],
]);

/** A notification from the server, ready to show. A resolved one has nothing left to do. */
export function described(notification) {
  const kind = KINDS.get(notification.kind) ?? { type: 'Notice', icon: 'bell' };
  return { ...notification, ...kind, action: notification.resolved ? undefined : kind.action };
}
