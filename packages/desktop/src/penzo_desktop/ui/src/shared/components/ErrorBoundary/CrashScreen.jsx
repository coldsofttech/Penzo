import Icon from '../Icon/Icon.jsx';

/** What is shown in place of a screen that crashed. */
export default function CrashScreen({ onReload }) {
  return (
    <main className="crash">
      <div className="crash-card">
        <img className="crash-logo" src={`${import.meta.env.BASE_URL}logo.svg`} alt="Penzo" />
        <div role="alert">
          <h1>Something went wrong</h1>
          <p>Penzo couldn&apos;t show this screen. Anything you already saved is still there.</p>
        </div>
        <button type="button" className="crash-reload" onClick={onReload}>
          <Icon name="arrow-clockwise" /> Reload Penzo
        </button>
        <p className="crash-hint">If it happens again, close Penzo and open it again.</p>
      </div>
    </main>
  );
}
