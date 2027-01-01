import { useEffect, useState } from 'react';
import { appInfo } from '../../api/core/index.js';
import { getLicense } from '../../api/license/index.js';
import { useAction } from '../../hooks/useAction.js';
import { show } from '../../shared/components/DateField/dates.js';
import AboutTile from './AboutTile.jsx';
import { PLAN_NAMES } from './license/plans.js';

/** What Penzo is, the version running, and the plan. */
export default function AboutSettings() {
  const [about, setAbout] = useState(null);
  const [license, setLicense] = useState(null);
  const app = useAction();
  const plan = useAction();

  useEffect(() => {
    app.run(async () => setAbout(await appInfo()));
  }, [app.run]);
  useEffect(() => {
    plan.run(async () => setLicense(await getLicense()));
  }, [plan.run]);

  const until = license?.expires && show(license.expires.slice(0, 10));
  const error = app.error || plan.error;

  return (
    <section className="plain" aria-label="About">
      <div className="hero">
        <img src={`${import.meta.env.BASE_URL}logo.svg`} alt="" />
        <div>
          <h2>Penzo {about && <span className="pill">Version {about.version}</span>}</h2>
          <p className="muted">
            A home for your family&apos;s money: keep your accounts, banks and spending categories
            together, on your own computer.
          </p>
        </div>
      </div>
      {license && (
        <dl className="tiles">
          <AboutTile icon="patch-check" label="License">
            {license.active ? PLAN_NAMES[license.type] : 'Free'}
            {license.active && until && <small className="muted">Until {until}</small>}
          </AboutTile>
        </dl>
      )}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
