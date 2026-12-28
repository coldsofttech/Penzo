import { useEffect, useState } from 'react';
import { checkFeed, getFeed, installFeed, setFeedAutoCheck } from '../../api/feed/index.js';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';
import { useAction } from '../../hooks/useAction.js';
import { updateSummary } from '../updates/summary.js';

/** Bank profile updates and new releases, for the admin. */
export default function UpdateSettings() {
  const [feed, setFeed] = useState(null);
  const [checked, setChecked] = useState(false);
  const [message, setMessage] = useState('');
  const { run, error, busy, clear } = useAction();

  useEffect(() => {
    run(async () => setFeed(await getFeed()));
  }, [run]);

  const toggle = (enabled) => run(async () => setFeed(await setFeedAutoCheck(enabled)));
  const check = () =>
    run(async () => {
      setMessage('');
      setFeed(await checkFeed());
      setChecked(true);
    });
  const install = () =>
    run(async () => {
      setFeed(await installFeed());
      setMessage('Bank profiles updated.');
    });

  const found = feed ? updateSummary(feed) : [];
  let state = checked ? 'Penzo is up to date' : 'Not checked yet';
  if (found.length) state = 'Updates available';
  if (feed && !feed.configured) state = 'Not set up in this version';

  return (
    <section className="plain" aria-label="Updates">
      <ErrorBanner message={error} onClose={clear} />
      {feed && (
        <div className="tile update-tile">
          <span className="account-icon">
            <Icon name="arrow-repeat" />
          </span>
          <div>
            <h3>Updates</h3>
            <p className="update-state" aria-live="polite">
              {state}
            </p>
            {found.map((line) => (
              <p key={line}>{line}</p>
            ))}
          </div>
          <div className="update-actions">
            {feed.configured && (
              <button type="button" onClick={check} disabled={busy}>
                {busy ? 'Working…' : 'Check now'}
              </button>
            )}
            {feed.profiles.length > 0 && (
              <button type="button" className="button-primary" onClick={install} disabled={busy}>
                Update bank profiles
              </button>
            )}
            {feed.release_url && (
              <a href={feed.release_url} target="_blank" rel="noreferrer">
                Download Penzo {feed.release_version}
              </a>
            )}
          </div>
          <footer>
            <label className="check-row">
              <input
                type="checkbox"
                checked={feed.auto_check}
                onChange={(event) => toggle(event.target.checked)}
              />
              Check for updates when Penzo starts
            </label>
            <p className="muted">
              Nothing about you or your money is sent, and nothing is installed until you choose to.
            </p>
          </footer>
        </div>
      )}
      <SuccessBanner message={message} onClose={() => setMessage('')} />
    </section>
  );
}
