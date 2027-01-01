import { useContext } from 'react';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import Skeleton from '../../../shared/components/Skeleton/Skeleton.jsx';
import { UpgradeContext } from '../../../shared/upgrade.js';
import SizedWidget from '../SizedWidget.jsx';
import UsageRow from './UsageRow.jsx';
import { useUsage } from './useUsage.js';

/** How much of the Free plan's limits is used; the admin can go on to the plans. */
export default function UsageWidget({ settings, onChange }) {
  const { rows, error } = useUsage();
  const upgrade = useContext(UpgradeContext);

  let body;
  if (error) body = <ErrorBanner message={error} />;
  else if (!rows) body = <Skeleton />;
  else if (settings.size === 'square') {
    const full = rows.filter((row) => row.limit !== null && row.used >= row.limit);
    body = (
      <p className="notice-count">
        <strong>{full.length}</strong> of {rows.length} limits reached
      </p>
    );
  } else {
    body = (
      <ul className="widget-list">
        {rows.map((row) => (
          <UsageRow key={row.key} row={row} />
        ))}
      </ul>
    );
  }

  return (
    <SizedWidget
      icon="speedometer2"
      title="Plan usage"
      subtitle="Free"
      {...{ settings, onChange }}
      // The plans page is the admin's.
      footer={
        upgrade?.admin && (
          <button type="button" className="widget-link" onClick={upgrade.open}>
            Plans &amp; features <Icon name="arrow-right" />
          </button>
        )
      }
    >
      {body}
    </SizedWidget>
  );
}
