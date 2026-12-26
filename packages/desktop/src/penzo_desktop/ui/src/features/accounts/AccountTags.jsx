/** The states an account can be in. */
export default function AccountTags({ account }) {
  return (
    <>
      {account.closed_at && <span className="tag">Closed</span>}
      {account.read_only && <span className="tag">Read-only</span>}
    </>
  );
}
