import { BalanceFigure } from './BalanceFigure.jsx';
import { accountFigure } from './opening.js';

/** What the account holds in each of its other currencies. */
export default function OtherFigures({ account }) {
  return (account.other_currencies ?? []).map((held) => {
    const { currency, balance_minor: balance, net_minor: net } = held;
    const figure = accountFigure(balance, net, account.type, currency);
    return (
      figure && (
        <BalanceFigure
          key={currency}
          figure={figure}
          date={figure.net ? held.net_date : held.balance_date}
          id={`${account.id}:${currency}`}
          currency={currency}
        />
      )
    );
  });
}
