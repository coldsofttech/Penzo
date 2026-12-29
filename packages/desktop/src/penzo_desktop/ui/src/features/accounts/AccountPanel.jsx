import AccountForm from './AccountForm.jsx';
import AccountTransactions from './AccountTransactions.jsx';

/**
 * One account: its form and, while it is only being looked at, its transactions.
 * With no `account` the form adds one. `children` are the confirmation popups.
 */
export default function AccountPanel(props) {
  const { editing, account, data, session, error, onChanged, children } = props;
  const viewing = !editing;
  return (
    <>
      <div className="account-panel">
        {error && <p role="alert">{error}</p>}
        <AccountForm
          // A new form for each mode, so the Edit button never turns into Save mid-click.
          key={editing ? 'edit' : 'view'}
          viewing={viewing}
          account={account}
          startType={props.startType}
          room={data.room}
          currencies={data.currencies}
          institutions={data.institutions}
          countries={data.countries}
          rules={data.rules}
          taxRegion={session.tax_region}
          mainCurrency={session.main_currency}
          onSave={props.onSave}
          onEdit={props.onEdit}
          onReopen={props.onReopen}
          onDelete={props.onDelete}
          onClose={props.onClose}
          onCancel={props.onCancel}
        />
        {children}
      </div>
      {viewing && (
        <AccountTransactions
          key={account.id}
          account={account}
          session={session}
          pageSize={props.pageSize}
          onChanged={onChanged}
        />
      )}
    </>
  );
}
