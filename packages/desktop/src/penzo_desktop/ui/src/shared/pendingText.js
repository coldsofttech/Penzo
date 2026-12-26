import { countryLabel } from './countries.js';

/** Who typed a name waiting for approval, and for which countries. */
export function addedBy({ profiles, own_profile: own }) {
  const others = profiles.filter((name) => name !== own);
  return `Added by ${(own ? ['you', ...others] : others).join(', ')}`;
}

export const countriesOf = ({ countries }) => countries.map(countryLabel).join(', ');
