import { useEffect, useState } from 'react';
import { getLicense, getPlans } from '../../api/license/index.js';
import { useAction } from '../../hooks/useAction.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import PlanTable from './PlanTable.jsx';
import { contentRows, featureRows, limitRows, reportingRows } from './rows.js';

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
          <PlanTable
            title="Limits"
            icon="speedometer2"
            rows={limitRows(data.plans.limits)}
            pro={data.pro}
          />
          <PlanTable
            title="Built-in content"
            icon="collection"
            rows={contentRows(data.plans.content)}
            pro={data.pro}
          />
          <PlanTable
            title="Features"
            icon="stars"
            rows={featureRows(data.plans.content)}
            pro={data.pro}
          />
          <PlanTable
            title="Views and reporting"
            icon="bar-chart"
            rows={reportingRows()}
            pro={data.pro}
          />
          <p className="plans-note">
            <Icon name="info-circle" />
            The 14-day trial adds only Pro’s families and profiles, banks and companies, categories
            and accounts.
          </p>
        </>
      )}
    </>
  );
}
