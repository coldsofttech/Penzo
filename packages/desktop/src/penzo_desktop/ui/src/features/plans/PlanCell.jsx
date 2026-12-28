import Icon from '../../shared/components/Icon/Icon.jsx';
import { NONE } from './rows.js';

/** One value: a tick or dash, "No limit", a figure with what it holds, or plain text. */
export default function PlanCell({ value }) {
  if (typeof value === 'boolean') {
    return (
      <span className={value ? 'plans-yes' : 'plans-no'}>
        <Icon name={value ? 'check-circle-fill' : 'dash'} />
        <span className="plans-hidden">{value ? 'Included' : 'Not included'}</span>
      </span>
    );
  }
  if (value === NONE) {
    return (
      <span className="plans-unlimited">
        <Icon name="infinity" />
        {NONE}
      </span>
    );
  }
  if (!Array.isArray(value)) return <span className="plans-figure">{value}</span>;
  const [figure, about] = value;
  return (
    <>
      <span className="plans-figure">{figure}</span>
      {about && <small>{about}</small>}
    </>
  );
}
