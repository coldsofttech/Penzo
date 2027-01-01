import { useEffect, useState } from 'react';
import { getLicense, getPlans } from '../../api/license/index.js';
import { useAction } from '../../hooks/useAction.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import PlanTable from './PlanTable.jsx';
import { NOTE, sections } from './rows.js';

/** What Free and Pro give, side by side. For the admin. */
export default function PlansScreen({ onViewLicense }) {
  const [data, setData] = useState(null);
  const { run, error } = useAction();

  useEffect(() => {
    run(async () => {
      const [plans, license] = await Promise.all([getPlans(), getLicense()]);
      setData({ plans, pro: license.active && license.type === 'pro' });
    });
  }, [run]);

  return (
    <>
      <PageHeader icon="gem" title="Plans & features" summary="What Free and Pro include">
        {data && (
          <button type="button" className="plans-cta" onClick={onViewLicense}>
            <Icon name={data.pro ? 'patch-check' : 'gem'} />
            {data.pro ? 'View license' : 'Upgrade to Pro'}
          </button>
        )}
      </PageHeader>
      {error && <p role="alert">{error}</p>}
      {!data && !error && <Skeleton />}
      {data && (
        <>
          {sections(data.plans).map((section) => (
            <PlanTable key={section.title} {...section} pro={data.pro} />
          ))}
          <p className="plans-note">
            <Icon name="info-circle" />
            {NOTE}
          </p>
        </>
      )}
    </>
  );
}
