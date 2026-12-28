import TransactionsBoard from '../transactions/TransactionsBoard.jsx';

/** One account's transactions, in a card below it. */
export default function AccountTransactions({ account, session, pageSize, onChanged }) {
  return (
    <section className="card account-transactions" aria-labelledby="account-transactions">
      <TransactionsBoard
        session={session}
        pageSize={pageSize}
        accountId={account.id}
        everyone={account.own === false}
        onChanged={onChanged}
        heading={(data, add) => (
          <div className="account-transactions-heading">
            <h2 id="account-transactions">Transactions</h2>
            {data && <p className="muted">{data.total_count} found</p>}
            {add}
          </div>
        )}
      />
    </section>
  );
}
