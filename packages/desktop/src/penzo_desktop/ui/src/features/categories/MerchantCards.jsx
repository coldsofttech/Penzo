import Icon from '../../shared/components/Icon/Icon.jsx';
import MerchantMenu from './MerchantMenu.jsx';
import PrivateNote from '../../shared/components/PrivateNote/PrivateNote.jsx';

/** The merchants as cards, laid out as accounts are. */
export default function MerchantCards({ rows, ...on }) {
  return (
    <ul className="accounts accounts--cards">
      {rows.map(({ merchant, icon, values }) => (
        <li key={merchant.id} className="account account--bank">
          <span className="account-icon">
            <Icon name={icon} />
          </span>
          <div className="account-text">
            <strong>{merchant.name}</strong>
            <small>{values.category}</small>
            <PrivateNote item={merchant} />
          </div>
          {/* The source comes first, so it sits at the far right. */}
          <div className="account-tags">
            <span className="tag">{values.source}</span>
            <span className="tag">{values.type}</span>
          </div>
          <MerchantMenu merchant={merchant} {...on} />
        </li>
      ))}
    </ul>
  );
}
