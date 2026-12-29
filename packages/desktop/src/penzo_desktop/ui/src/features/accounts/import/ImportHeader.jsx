import Icon from '../../../shared/components/Icon/Icon.jsx';
import PageHeader from '../../../shared/components/PageHeader/PageHeader.jsx';
import { TYPE_ICONS } from '../types.js';
import { ACCOUNTS_PAGE } from './importPage.js';

/** The page's title, the account as badges and, as `children`, the steps. */
export default function ImportHeader({ account, page = ACCOUNTS_PAGE, children }) {
  const badges = (
    <span className="account-tags import-badges">
      <span className="tag import-badge-account">
        <Icon name={TYPE_ICONS.get(account.type) ?? 'folder'} /> {account.name}
      </span>
      {account.institution && <span className="tag import-badge-bank">{account.institution}</span>}
      <span className="tag import-badge-currency">{account.currency}</span>
    </span>
  );
  return (
    <PageHeader {...page} summary={badges}>
      {children}
    </PageHeader>
  );
}
