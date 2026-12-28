import { updateSummary } from '../../updates/summary.js';

const approvals = (notices, onRead) =>
  notices
    .filter((notice) => !notice.resolved)
    .map((notice) => ({
      id: notice.id,
      icon: notice.icon,
      title: notice.title,
      text: notice.text,
      view: notice.action?.view ?? 'notifications',
      onOpen: notice.read ? undefined : () => onRead(notice.id),
    }));

const updates = (feed) =>
  (feed ? updateSummary(feed) : []).map((line) => ({
    id: line,
    icon: 'arrow-repeat',
    title: 'Update available',
    text: line,
    view: 'updates',
  }));

const warnings = (accounts) =>
  accounts.flatMap((account) => {
    const warning = (kind, title, text) => ({
      id: `${kind}-${account.id}`,
      icon: 'exclamation-triangle',
      title: `${account.name} ${title}`,
      text,
      view: 'accounts',
    });
    const found = [];
    if (account.balance_minor === null) {
      found.push(warning('balance', 'has no opening balance', 'It is left out of your totals.'));
    }
    if (account.read_only) {
      found.push(warning('locked', 'is read-only', 'It is over the limit of your plan.'));
    }
    return found;
  });

/** Everything Penzo has to tell the profile now, each with the page that deals with it. */
export const noticeList = ({ notices, onRead, feed, accounts }) => [
  ...approvals(notices, onRead),
  ...updates(feed),
  ...warnings(accounts),
];
