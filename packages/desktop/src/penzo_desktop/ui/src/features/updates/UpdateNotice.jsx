import { useEffect, useState } from 'react';
import { checkFeed, getFeed } from '../../api/feed/index.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { updateSummary } from './summary.js';

/** Checks the feed once the admin is signed in, and offers what it finds. Installs nothing. */
export default function UpdateNotice({ admin, onOpen }) {
  const [lines, setLines] = useState([]);

  useEffect(() => {
    if (!admin) return undefined;
    let current = true;
    const check = async () => {
      const feed = await getFeed();
      if (!feed.configured || !feed.auto_check) return;
      const found = updateSummary(await checkFeed());
      if (current) setLines(found);
    };
    // Being offline must not get in the way; Settings shows why a check fails.
    check().catch(() => {});
    return () => {
      current = false;
    };
  }, [admin]);

  return (
    <div className="toast-area toast-area--top" role="status">
      {admin && lines.length > 0 && (
        <div className="toast">
          <header>
            <span className="account-icon">
              <Icon name="bell" />
            </span>
            <span className="toast-kind">Updates</span>
            <button
              type="button"
              className="toast-close"
              aria-label="Close"
              onClick={() => setLines([])}
            >
              <Icon name="x-lg" />
            </button>
          </header>
          <strong>Updates are available</strong>
          {lines.map((line) => (
            <p key={line}>{line}</p>
          ))}
          <footer>
            <button
              type="button"
              className="button-primary"
              onClick={() => {
                setLines([]);
                onOpen('updates');
              }}
            >
              Review <Icon name="arrow-right" />
            </button>
          </footer>
        </div>
      )}
    </div>
  );
}
