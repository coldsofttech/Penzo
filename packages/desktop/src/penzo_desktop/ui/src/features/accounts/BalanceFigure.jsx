import Converted from '../../shared/components/ShowIn/Converted.jsx';
import { show } from '../../shared/components/DateField/dates.js';
import { moneyTone } from '../../shared/moneyColours.js';

/** The date a figure stands at, or nothing without one. */
export function BalanceDate({ date }) {
  return date ? <small> as at {show(date)}</small> : null;
}

/** One balance with the date it stands at. `id` offers it in another currency. */
export function BalanceFigure({ figure, date, id, currency }) {
  return (
    <span className={`account-balance ${moneyTone(figure.minor)}`}>
      <small>{figure.label}</small> <span>{figure.amount}</span>
      <BalanceDate date={date} />
      {id && <Converted id={id} currency={currency} />}
    </span>
  );
}
