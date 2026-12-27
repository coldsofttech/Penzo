import Matches from '../../shared/components/NoMatches/NoMatches.jsx';

/** Shown when the filters leave no account to list. */
export default function NoMatches({ total, family, onClear }) {
  const whose = family ? "the family's" : 'your';
  const one = family ? "The family's only account is" : 'Your account is';
  const hidden = total === 1 ? one : `All ${total} of ${whose} accounts are`;
  return (
    <Matches
      title="No accounts match these filters."
      hint={`${hidden} hidden. Try another search, or clear the filters.`}
      clearLabel="Show all accounts"
      onClear={onClear}
    />
  );
}
