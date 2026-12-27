/** What can be done from the view of an account: reopen a closed one, else edit it. */
export default function ViewActions({ account, onEdit, onReopen }) {
  // Another profile's account can only be looked at.
  // A read-only account, over the plan's limit, can be neither.
  const closed = Boolean(account.closed_at);
  if (account.own === false || (!closed && account.read_only)) return null;
  return (
    <button type="button" className="button-primary" onClick={closed ? onReopen : onEdit}>
      <i className={closed ? 'bi bi-arrow-counterclockwise' : 'bi bi-pencil'} aria-hidden="true" />{' '}
      {closed ? 'Reopen' : 'Edit'}
    </button>
  );
}
