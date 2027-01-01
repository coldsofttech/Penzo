import Icon from '../../shared/components/Icon/Icon.jsx';
import { countryLabel, offeredCountries } from '../../shared/countries.js';
import { kindIcon, kindLabel, sourceLabel } from './types.js';

/** What an institution shows about itself, on its card and in the form's preview. */
export default function InstitutionSummary({ name, kind, custom, ...where }) {
  return (
    <>
      <span className="account-icon">
        <Icon name={kindIcon(kind)} />
      </span>
      <div className="account-text">
        <strong>{name}</strong>
        <small>{kindLabel(kind)}</small>
      </div>
      <div className="account-tags">
        <span className="tag">{sourceLabel({ custom })}</span>
        {offeredCountries(where).map((code) => (
          <span key={code} className="tag">
            {countryLabel(code)}
          </span>
        ))}
      </div>
    </>
  );
}
