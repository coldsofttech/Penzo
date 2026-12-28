import Icon from '../../shared/components/Icon/Icon.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { PERIOD_OPTIONS } from '../transactions/periods.js';

/** The page's period and, behind the gear, what can be added back. */
export default function HomeToolbar({ period, onPeriod, editing, onEditing, removed, onAdd }) {
  return (
    <div className="home-toolbar">
      {editing && (
        <div className="widget-tray" role="group" aria-label="Add widgets">
          {removed.length ? (
            removed.map(({ id, title }) => (
              <button key={id} type="button" aria-label={`Add ${title}`} onClick={() => onAdd(id)}>
                <Icon name="plus-lg" /> {title}
              </button>
            ))
          ) : (
            <span className="muted">Drag widgets to move them.</span>
          )}
        </div>
      )}
      <SelectField label="Period" value={period} options={PERIOD_OPTIONS} onChange={onPeriod} />
      <button
        type="button"
        className={`home-gear${editing ? ' button-primary' : ''}`}
        aria-label={editing ? 'Finish customising' : 'Customise home page'}
        onClick={() => onEditing(!editing)}
      >
        <Icon name={editing ? 'check-lg' : 'gear'} />
      </button>
    </div>
  );
}
