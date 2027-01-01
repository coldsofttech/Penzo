import { useMemo, useState } from 'react';
import { useAddonActions } from '../../hooks/useAddonActions.js';
import AdminBadge from '../../shared/components/AdminBadge/AdminBadge.jsx';
import GreetingBanner from './greeting/GreetingBanner.jsx';
import { HomeContext } from './HomeContext.js';
import HomeGrid from './HomeGrid.jsx';
import HomeToolbar from './HomeToolbar.jsx';
import { onPlan } from './newWidgets.js';
import GettingStarted from './started/GettingStarted.jsx';
import { useFree } from './useFree.js';
import { useHomeWidgets } from './useHomeWidgets.js';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import { addable, added } from './widgets.js';

const NONE = [];
const nothing = () => {};

/** The dashboard: widgets the profile can arrange. */
export default function Home({ profile, familyName, admin, profileId, mainCurrency, ...links }) {
  const free = useFree();
  const converts = useAddonActions()('currency.totals');
  const charts = Boolean(useAddon('reporting-widget'));
  const gaps = useAddonActions()('statements.missing-months-all');
  const regular = Boolean(useAddon('regular-upcoming'));
  const { saved, change, replace } = useHomeWidgets(profileId, free, admin);
  const { notices = NONE, onRead = nothing, onOpen = nothing } = links;
  const context = useMemo(
    () => ({ notices, onRead, onOpen, mainCurrency }),
    [notices, onRead, onOpen, mainCurrency],
  );
  const [editing, setEditing] = useState(false);
  const [period, setPeriod] = useState('last_30_days');
  // A name such as "Demo Family" already says what it is.
  const family = /\bfamily$/i.test(familyName.trim()) ? familyName : `${familyName} family`;

  return (
    <HomeContext value={context}>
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
        addable={onPlan(addable(saved), free, converts, charts, gaps, regular, admin)}
        onAdd={(id) => replace(added(saved, id))}
      />
      <GettingStarted admin={admin} />
      <HomeGrid {...{ saved, editing, period, admin }} onChange={change} onLayout={replace} />
    </HomeContext>
  );
}
