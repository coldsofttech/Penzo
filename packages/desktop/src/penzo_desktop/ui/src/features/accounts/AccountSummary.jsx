import { useContext } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { RevealContext } from '../../shared/privacy.js';
import { detailFields, shownDetails } from './details.js';
import { TYPE_ICONS, typeLabel } from './types.js';

/** What an account shows about itself, in the list and in the builder's preview. */
export default function AccountSummary(props) {
  const { name, institution, type, currency, country, numbers, endingsOnly, children } = props;
  const revealed = useContext(RevealContext);
  const details = shownDetails(detailFields(type, country), numbers, revealed, endingsOnly);
  return (
    <>
      <span className="account-icon">
        <Icon name={TYPE_ICONS.get(type) ?? 'folder'} />
      </span>
      <div className="account-text">
        <strong>{name}</strong>
        <small>{[institution, typeLabel(type)].filter(Boolean).join(' · ')}</small>
      </div>
      <div className="account-tags">
        <span className="tag">{currency}</span>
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
