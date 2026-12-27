import Icon from '../../shared/components/Icon/Icon.jsx';
import PrivateNote from './PrivateNote.jsx';

/** A merchant's icon and name, laid out as banks and companies are. */
export default function MerchantName({ merchant, icon, children }) {
  return (
    <div className="accounts-table-name">
      <span className="account-icon">
        <Icon name={icon} />
      </span>
      <span className="account-text">
        <strong>{merchant.name}</strong>
        <PrivateNote category={merchant} />
        {children}
      </span>
    </div>
  );
}
