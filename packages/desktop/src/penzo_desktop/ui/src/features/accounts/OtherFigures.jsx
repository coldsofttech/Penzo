import Converted from '../../shared/components/ShowIn/Converted.jsx';
import { moneyTone } from '../../shared/moneyColours.js';
import { accountFigure } from './opening.js';

/** What the account holds in each of its other currencies. */
export default function OtherFigures({ account }) {
  return (account.other_currencies ?? []).map((held) => {
    const { currency, balance_minor: balance, net_minor: net } = held;
    const figure = accountFigure(balance, net, account.type, currency);
    return (
      figure && (
        <span key={currency} className={`account-balance ${moneyTone(figure.minor)}`}>
          <small>{figure.label}</small> <span>{figure.amount}</span>
          <Converted id={`${account.id}:${currency}`} currency={currency} />
        </span>
      )
    );
  });
}
