import { useContext } from 'react';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import { HomeContext } from '../HomeContext.js';
import { PAGES } from './pages.js';
import { useGettingStarted } from './useGettingStarted.js';

const STEPS = new Map([
  ['profiles', { label: 'Set up profiles', view: 'profiles' }],
  ['account', { label: 'Add an account', view: 'accounts' }],
  // Statements are imported from the accounts page.
  ['transaction', { label: 'Import or add transactions', view: 'accounts' }],
  [
    'review',
    {
      label: 'Review your transactions',
      hint: 'Correct one merchant or category.',
      view: 'transactions',
    },
  ],
]);

/** The card above the widgets until every first step is done. It cannot be moved or removed. */
export default function GettingStarted({ admin }) {
  const { onOpen } = useContext(HomeContext);
  const { steps, error } = useGettingStarted();
  if (error) return <ErrorBanner message={error} />;
  if (!steps) return null;
  // Only the admin can open the profiles page.
  const pages = PAGES.filter((page) => admin || page.view !== 'profiles');

  return (
    <section className="card widget getting-started" aria-label="Getting started">
      <div>
        <h2>Welcome to Penzo</h2>
        <nav aria-label="Main pages">
          <ul className="widget-list">
            {pages.map(({ view, label, icon, about }) => (
              <li key={view}>
                <button type="button" className="widget-row" onClick={() => onOpen(view)}>
                  <span className="account-icon">
                    <Icon name={icon} />
                  </span>
                  <span>
                    <strong>{label}</strong>
                    <small className="muted">{about}</small>
                  </span>
                  <Icon name="chevron-right" />
                </button>
              </li>
            ))}
          </ul>
        </nav>
      </div>
      <div>
        <h2>Getting started</h2>
        <p className="muted">
          {steps.filter((step) => step.done).length} of {steps.length} done
        </p>
        <ul className="widget-list">
          {steps.map(({ key, done }) => {
            const { label, hint, view } = STEPS.get(key);
            return (
              <li key={key} className={done ? 'done' : undefined}>
                <button type="button" className="widget-row" onClick={() => onOpen(view)}>
                  <Icon name={done ? 'check-circle-fill' : 'circle'} />
                  <span>
                    <strong>{label}</strong>
                    {done && <span className="visually-hidden"> (done)</span>}
                    {hint && <small className="muted">{hint}</small>}
                  </span>
                  <Icon name="chevron-right" />
                </button>
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}
