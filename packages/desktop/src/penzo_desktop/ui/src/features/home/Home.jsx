import { useState } from 'react';
import AdminBadge from '../../shared/components/AdminBadge/AdminBadge.jsx';
import GreetingBanner from './greeting/GreetingBanner.jsx';
import HomeGrid from './HomeGrid.jsx';
import HomeToolbar from './HomeToolbar.jsx';
import { useHomeWidgets } from './useHomeWidgets.js';
import { settingsFor, WIDGETS } from './widgets.js';

/** The dashboard: widgets the profile can arrange. */
export default function Home({ profile, familyName, admin, profileId }) {
  const { saved, change, replace } = useHomeWidgets(profileId);
  const [editing, setEditing] = useState(false);
  const [period, setPeriod] = useState('last_30_days');
  // A name such as "Demo Family" already says what it is.
  const family = /\bfamily$/i.test(familyName.trim()) ? familyName : `${familyName} family`;

  return (
    <>
      <GreetingBanner name={profile.name} born={profile.date_of_birth} type={profile.type}>
        <span className="family-badge">{family}</span>
        {admin && (
          <>
            {' '}
            <AdminBadge />
          </>
        )}
      </GreetingBanner>
      <HomeToolbar
        {...{ period, editing }}
        onPeriod={setPeriod}
        onEditing={setEditing}
        removed={WIDGETS.filter(({ id }) => settingsFor(saved, id).hidden)}
        onAdd={(id) => change(id, { hidden: false })}
      />
      <HomeGrid {...{ saved, editing, period, admin }} onChange={change} onLayout={replace} />
    </>
  );
}
