import { useContext } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Converted from '../../shared/components/ShowIn/Converted.jsx';
import { currenciesOf } from '../../shared/currencies.js';
import { RevealContext } from '../../shared/privacy.js';
import { detailFields, shownDetails } from './details.js';
import { moneyTone } from '../../shared/moneyColours.js';
import { accountFigure } from './opening.js';
import OtherFigures from './OtherFigures.jsx';
import { TYPE_ICONS, typeLabel } from './types.js';

/** What an account shows about itself, in the list and in the builder's preview. */
export default function AccountSummary(props) {
  const { name, institution, type, currency, country, numbers, endingsOnly, children } = props;
  const { balance_minor: balance, net } = props;
  const revealed = useContext(RevealContext);
  const details = shownDetails(detailFields(type, country), numbers, revealed, endingsOnly);
  const figure = accountFigure(balance, net, type, currency);
  return (
    <>
      <span className="account-icon">
        <Icon name={TYPE_ICONS.get(type) ?? 'folder'} />
      </span>
      <div className="account-text">
        <strong>{name}</strong>
        <small>{[institution, typeLabel(type)].filter(Boolean).join(' · ')}</small>
        {figure && (
          <span className={`account-balance ${moneyTone(figure.minor)}`}>
            <small>{figure.label}</small> <span>{figure.amount}</span>
            {props.id && <Converted id={`${props.id}:${currency}`} currency={currency} />}
          </span>
        )}
        <OtherFigures account={props} />
      </div>
      <div className="account-tags">
        <span className="tag">{currenciesOf(props).join(' · ')}</span>
        {details.map((detail) => (
          <span key={detail.name} className="tag" title={detail.label}>
            {detail.text}
          </span>
        ))}
        {children}
      </div>
    </>
  );
}
