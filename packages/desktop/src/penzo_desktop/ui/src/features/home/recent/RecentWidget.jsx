import { useContext, useState } from 'react';
import { listTransactions } from '../../../api/transactions/index.js';
import CategoryIcon from '../../../shared/components/CategoryIcon/CategoryIcon.jsx';
import { show } from '../../../shared/components/DateField/dates.js';
import { moneyTone } from '../../../shared/moneyColours.js';
import { HomeContext } from '../HomeContext.js';
import { useAnswer } from '../useAnswer.js';
import { useMoney } from '../useMoney.js';
import { useCategoryIcons } from '../useSpending.js';
import Widget from '../Widget.jsx';
import WidgetBody from '../WidgetBody.jsx';
import RecentSettings from './RecentSettings.jsx';

/** The latest transactions. Nothing is changed here; a row opens Transactions. */
export default function RecentWidget({ settings, admin, onChange }) {
  const { onOpen } = useContext(HomeContext);
  const money = useMoney();
  const icons = useCategoryIcons();
  const [editing, setEditing] = useState(false);
  const { count, account } = settings;
  const family = admin && settings.scope === 'family';
  const { data, error } = useAnswer(`${count} ${account} ${family}`, async () => {
    const query = { page: 1, page_size: count, sort: 'date', account_id: account };
    return (await listTransactions({ ...query, everyone: family })).items;
  });

  return (
    <Widget
      icon="receipt"
      title="Recent transactions"
      subtitle={[family && 'Family', `Latest ${count}`].filter(Boolean).join(' · ')}
      className={`sized-list size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      <WidgetBody
        error={error}
        loading={!data}
        empty={data?.length === 0}
        icon="receipt"
        none="No transactions yet."
      >
        <ul className="widget-list">
          {data?.map((row) => (
            <li key={row.id}>
              <button type="button" className="widget-row" onClick={() => onOpen('transactions')}>
                <CategoryIcon name={icons.get(row.category_id)} />
                <span>
                  <strong>{row.merchant || row.description || 'No description'}</strong>
                  <small className="muted">
                    {show(row.date)}
                    <span className="row-category"> · {row.category_name}</span>
                  </small>
                </span>
                <strong
                  className={
                    row.fee_of_id ? 'muted' : moneyTone(row.amount_minor, Boolean(row.transfer_id))
                  }
                >
                  {money(row.amount_minor, row.currency)}
                </strong>
              </button>
            </li>
          ))}
        </ul>
      </WidgetBody>
      {editing && (
        <RecentSettings {...{ settings, admin, onChange }} onClose={() => setEditing(false)} />
      )}
    </Widget>
  );
}
