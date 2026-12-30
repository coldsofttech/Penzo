import { useEffect, useState } from 'react';
import { dismissLicenseNotice, getLicense } from '../../api/license/index.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { noticeText } from './noticeText.js';

const SOON_DAYS = 30;

function tone({ status, days_left: days }) {
  if (status === 'expired' || days === 0) return 'urgent';
  return days <= SOON_DAYS ? 'soon' : 'later';
}

/** A quiet warning that the licence is ending. Closed, it returns at the next threshold. */
export default function LicenseBanner({ view, admin, onOpen }) {
  const [license, setLicense] = useState(null);

  // Read again on each page, so a new or removed license shows without a restart.
  useEffect(() => {
    let current = true;
    getLicense().then(
      (found) => current && setLicense(found),
      () => {}, // The banner is extra: the License tab reports problems.
    );
    return () => {
      current = false;
    };
  }, [view]);

  if (license?.notice == null) return null;

  const close = () => {
    setLicense(null);
    dismissLicenseNotice().catch(() => {});
  };

  return (
    <div className={`license-banner license-banner--${tone(license)}`} role="status">
      <Icon name="hourglass-split" />
      <span>{noticeText(license)}</span>
      {admin && (
        <button type="button" className="banner-link" onClick={() => onOpen('license')}>
          View license
          <Icon name="chevron-right" />
        </button>
      )}
      <button type="button" className="banner-close" aria-label="Dismiss" onClick={close}>
        <Icon name="x-lg" />
      </button>
    </div>
  );
}
