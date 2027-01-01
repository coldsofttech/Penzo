import { useContext, useMemo } from 'react';
import { runAddonAction } from '../../../api/addons/index.js';
import AddonSlot from '../../../shared/components/AddonSlot/AddonSlot.jsx';
import Icon from '../../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../../shared/components/ProBadge/ProBadge.jsx';
import { UpgradeContext } from '../../../shared/upgrade.js';

/**
 * Where Pro makes a masked copy of the chosen statement, to send to support when Penzo does
 * not read it properly. Without Pro it says so, and an admin can see how to get it.
 */
export default function StatementSample({ file, password, account }) {
  const upgrade = useContext(UpgradeContext);
  const monthFirst = account?.country === 'US';
  const props = useMemo(
    () => ({ run: runAddonAction, file, password, monthFirst }),
    [file, password, monthFirst],
  );
  const fallback = (
    <section className="sample-help" aria-labelledby="sample-help-title">
      <Icon name="question-circle" />
      <div className="sample-help-text">
        <h3 id="sample-help-title">Statement not read correctly?</h3>
        <p>
          {upgrade?.admin ? (
            'Send support a copy with your details masked.'
          ) : (
            <>
              A masked sample can be sent to support <ProBadge />
            </>
          )}
        </p>
      </div>
      {upgrade?.admin && (
        <button type="button" onClick={() => upgrade.open()}>
          Send a masked sample to support <ProBadge />
        </button>
      )}
    </section>
  );
  return <AddonSlot slot="statement-sample" props={props} fallback={fallback} />;
}
