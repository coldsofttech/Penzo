import { ageOn } from '../../shared/components/DateField/dates.js';

const NEEDS = {
  junior: 'A junior must be under 18.',
  adult: 'An adult must be 18 or over.',
};

/** The other type, when the age on `born` does not fit `type`; otherwise null. */
export function fittingType(type, born) {
  const age = ageOn(born);
  if (age === null) return null;
  const fits = age >= 18 ? 'adult' : 'junior';
  return fits === type ? null : fits;
}

/** Says why the date of birth does not fit the type. `onSwitch` offers to change the type. */
export default function AgeMismatch({ type, born, onSwitch }) {
  const fits = fittingType(type, born);
  if (!fits) return null;
  const age = ageOn(born);
  return (
    <div className="age-mismatch">
      <span className="field-problem" role="alert">
        <i className="bi bi-exclamation-circle-fill" aria-hidden="true" />
        This date of birth makes them {age}. {NEEDS[type]}
      </span>
      {onSwitch && (
        <button type="button" onClick={() => onSwitch(fits)}>
          Change to {fits === 'adult' ? 'Adult' : 'Junior'}
        </button>
      )}
    </div>
  );
}
