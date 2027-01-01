import Icon from '../../shared/components/Icon/Icon.jsx';
import PlanCell from './PlanCell.jsx';

/**
 * One card comparing Free and Pro. `rows` are `[name, free, pro]`, and `pro` says which
 * plan is in use; leave it out to mark neither.
 */
export default function PlanTable({ title, icon, rows, pro }) {
  const plan = (name, current) => (
    <th scope="col">
      <span className={`plans-plan plans-plan--${name.toLowerCase()}`}>{name}</span>
      {current && <span className="plans-current">Your plan</span>}
    </th>
  );
  return (
    <table className="plans-table" aria-label={title}>
      <thead>
        <tr>
          <th scope="col" className="plans-title">
            <Icon name={icon} />
            {title}
          </th>
          {plan('Free', pro === false)}
          {plan('Pro', pro === true)}
        </tr>
      </thead>
      <tbody>
        {rows.map(([name, free, paid]) => (
          <tr key={name}>
            <th scope="row">{name}</th>
            <td>
              <PlanCell value={free} />
            </td>
            <td>
              <PlanCell value={paid} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
