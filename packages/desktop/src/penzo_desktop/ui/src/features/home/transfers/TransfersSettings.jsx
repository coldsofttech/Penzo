import ProChoice from '../ProChoice.jsx';
import { ScopeChoice } from '../settingsFields.jsx';
import WidgetSettings from '../WidgetSettings.jsx';

/** What the transfers widget can be set to. */
export default function TransfersSettings({ settings, admin, pro, onChange, onClose }) {
  return (
    <WidgetSettings name="Transfers" {...{ settings, onChange, onClose }}>
      {(draft, set) => (
        <div className="setting-pair">
          {admin && <ScopeChoice label="Whose money" value={draft.scope} onChange={set('scope')} />}
          <ProChoice
            label="Show"
            free={{ label: 'Latest transfers', icon: 'arrow-left-right' }}
            paid={{ label: 'Summary by route', icon: 'signpost-split' }}
            pro={pro}
            checked={draft.routes}
            refusal="The summary by route needs Pro."
            onChange={set('routes')}
          />
        </div>
      )}
    </WidgetSettings>
  );
}
