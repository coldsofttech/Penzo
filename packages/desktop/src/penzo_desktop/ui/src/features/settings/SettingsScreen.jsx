import SecurityNotice from '../../shared/components/SecurityNotice/SecurityNotice.jsx';
import AboutSettings from './AboutSettings.jsx';
import AvatarSettings from './AvatarSettings.jsx';
import FamilySettings from './FamilySettings.jsx';
import PasswordSettings from './PasswordSettings.jsx';
import RecoverySettings from './RecoverySettings.jsx';

export default function SettingsScreen({ session, onSession }) {
  const admin = session.is_admin;
  return (
    <>
      {admin && <FamilySettings taxRegion={session.tax_region} onSession={onSession} />}
      <AvatarSettings profileId={session.profile_id} />
      <PasswordSettings admin={admin} />
      {admin && <RecoverySettings familyName={session.family.name} />}
      <AboutSettings />
      <SecurityNotice />
    </>
  );
}
