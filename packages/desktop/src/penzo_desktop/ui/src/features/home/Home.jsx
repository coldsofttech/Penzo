import Avatar from '../../shared/components/Avatar/Avatar.jsx';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';

const FIGURES = [
  ['Balance', 'wallet2'],
  ['Money in', 'arrow-down-left-circle'],
  ['Money out', 'arrow-up-right-circle'],
];

/** The dashboard. There is no money data yet, so it shows no figures. */
export default function Home({ profile, familyName, admin }) {
  return (
    <>
      <header className="page-header">
        <div>
          <h1>Hello, {profile.name}</h1>
          <p className="muted">
            The {familyName} family{admin && ' · Admin'}
          </p>
        </div>
        <Avatar name={profile.avatar} />
      </header>
      <div className="grid grid-3">
        {FIGURES.map(([label, icon]) => (
          <section key={label} className="card" aria-label={label}>
            <p className="muted">
              <Icon name={icon} /> {label}
            </p>
            <p className="figure">No data yet</p>
          </section>
        ))}
      </div>
      <div className="grid grid-main">
        <section className="card">
          <h2>Recent activity</h2>
          <EmptyState icon="receipt">No transactions yet.</EmptyState>
        </section>
        <section className="card">
          <h2>Spending</h2>
          <EmptyState icon="pie-chart">Nothing to chart yet.</EmptyState>
        </section>
      </div>
    </>
  );
}
