import Matches from '../../shared/components/NoMatches/NoMatches.jsx';

/** Shown when the filters leave no account to list. */
export default function NoMatches({ total, onClear }) {
  const hidden = total === 1 ? 'Your account is' : `All ${total} of your accounts are`;
  return (
    <Matches
      title="No accounts match these filters."
      hint={`${hidden} hidden. Try another search, or clear the filters.`}
      clearLabel="Show all accounts"
      onClear={onClear}
    />
  );
}
