import { useState } from 'react';
import { show } from '../../../shared/components/DateField/dates.js';
import Pager from '../../../shared/components/Pager/Pager.jsx';
import { formatAmount } from '../../../shared/money.js';
import { paginate } from '../../../shared/paginate.js';
import { PAGE_SIZES } from '../../../shared/pageSizes.js';

const nameOf = (payment) => payment.merchant || payment.description || payment.category_name;

/** A page of the payments that can be linked, each with its own Link button. */
export default function PaymentTable({ payments, busy, onChoose }) {
  const [page, setPage] = useState(0);
  const [size, setSize] = useState(PAGE_SIZES[0]);
  const paging = { page, setPage, size, setSize };
  const view = paginate(payments, paging);
  return (
    <>
      <div className="refund-table">
        <table className="accounts-table">
          <thead>
            <tr>
              <th scope="col">Date</th>
              <th scope="col">Payee</th>
              <th scope="col">Category</th>
              <th scope="col">Account</th>
              <th scope="col" className="refund-amount">
                Amount
              </th>
              <th scope="col" aria-label="Actions" />
            </tr>
          </thead>
          <tbody>
            {view.shown.map((payment) => (
              <tr key={payment.id}>
                <td>{show(payment.date)}</td>
                <th scope="row">{nameOf(payment)}</th>
                <td>{payment.category_name}</td>
                <td>{payment.account_name}</td>
                <td className="refund-amount">
                  {formatAmount(payment.amount_minor, payment.currency)}
                </td>
                <td>
                  <button
                    type="button"
                    aria-label={`Link ${nameOf(payment)} on ${show(payment.date)}`}
                    disabled={busy}
                    onClick={() => onChoose(payment)}
                  >
                    Link
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Pager total={payments.length} view={view} paging={paging} />
    </>
  );
}
