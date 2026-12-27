import SecurityNotice from '../../shared/components/SecurityNotice/SecurityNotice.jsx';
import AboutSettings from './AboutSettings.jsx';
import AccountsViewSettings from './AccountsViewSettings.jsx';
import AvatarSettings from './AvatarSettings.jsx';
import FamilySettings from './FamilySettings.jsx';
import LicenseSettings from './license/LicenseSettings.jsx';
import PasswordSettings from './PasswordSettings.jsx';
import RecoverySettings from './RecoverySettings.jsx';

export default function SettingsScreen(props) {
  const {
    session,
    onSession,
    accountsView = 'rows',
    onAccountsView,
    pageSize = 10,
    onPageSize,
  } = props;
  const admin = session.is_admin;
  return (
    <>
      {admin && <FamilySettings taxRegion={session.tax_region} onSession={onSession} />}
      <AvatarSettings profileId={session.profile_id} />
      <AccountsViewSettings
        view={accountsView}
        onView={onAccountsView}
        pageSize={pageSize}
        onPageSize={onPageSize}
      />
      <PasswordSettings admin={admin} />
      {admin && <RecoverySettings familyName={session.family.name} />}
      {admin && <LicenseSettings />}
      <AboutSettings />
      <SecurityNotice />
    </>
  );
}
