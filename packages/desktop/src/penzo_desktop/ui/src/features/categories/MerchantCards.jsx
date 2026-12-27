import MerchantMenu from './MerchantMenu.jsx';
import MerchantName from './MerchantName.jsx';

/** The merchants as cards. */
export default function MerchantCards({ rows, ...on }) {
  return (
    <ul className="category-cards">
      {rows.map(({ merchant, icon, values }) => (
        <li key={merchant.id} className="category-card">
          <div className="category-row">
            <MerchantName merchant={merchant} icon={icon}>
              <span className="category-count">
                {values.category} · {values.type} · {values.source}
              </span>
            </MerchantName>
            <MerchantMenu merchant={merchant} {...on} />
          </div>
        </li>
      ))}
    </ul>
  );
}
