import Icon from '../../shared/components/Icon/Icon.jsx';
import PrivateNote from '../../shared/components/PrivateNote/PrivateNote.jsx';

/** A merchant's icon and name, laid out as banks and companies are. */
export default function MerchantName({ merchant, icon }) {
  return (
    <div className="accounts-table-name">
      <span className="account-icon">
        <Icon name={icon} />
      </span>
      <span className="account-text">
        <strong>{merchant.name}</strong>
        <PrivateNote item={merchant} />
      </span>
    </div>
  );
}
