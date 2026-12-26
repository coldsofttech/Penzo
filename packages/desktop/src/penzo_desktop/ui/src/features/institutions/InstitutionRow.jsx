import { countryLabel } from '../../shared/countries.js';
import { kindLabel } from './types.js';

/** One custom institution in the list, with its actions. */
export default function InstitutionRow({ institution, onEdit, onSplit, onDelete }) {
  const { name, kind, country } = institution;
  const action = (label, onClick) => (
    <button type="button" onClick={onClick} aria-label={`${label} ${name}`}>
      {label}
    </button>
  );

  return (
    <li>
      <span className="profile-name">
        {name}
        <small> {[kindLabel(kind), countryLabel(country)].filter(Boolean).join(' · ')}</small>
      </span>
      {action('Edit', onEdit)}
      {action('Split', onSplit)}
      {action('Delete', onDelete)}
    </li>
  );
}
