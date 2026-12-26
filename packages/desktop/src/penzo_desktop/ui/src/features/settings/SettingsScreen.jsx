import SecurityNotice from '../../shared/components/SecurityNotice.jsx';
import FamilySettings from './FamilySettings.jsx';
import PasswordSettings from './PasswordSettings.jsx';
import RecoverySettings from './RecoverySettings.jsx';

export default function SettingsScreen({ session, onSession }) {
  return (
    <>
      <FamilySettings taxRegion={session.tax_region} onSession={onSession} />
      <PasswordSettings />
      <RecoverySettings familyName={session.family.name} />
      <SecurityNotice />
    </>
  );
}
