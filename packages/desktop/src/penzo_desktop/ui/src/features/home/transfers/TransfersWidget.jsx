import { useContext, useState } from 'react';
import { getTransfers } from '../../../api/transactions/index.js';
import { periodFilters, periodLabel } from '../../transactions/periods.js';
import { HomeContext } from '../HomeContext.js';
import { useAnswer } from '../useAnswer.js';
import { useMoney } from '../useMoney.js';
import { usePro } from '../usePro.js';
import Widget from '../Widget.jsx';
import WidgetBody from '../WidgetBody.jsx';
import { RouteList, TransferList } from './TransferLists.jsx';
import TransfersSettings from './TransfersSettings.jsx';

const LATEST = 5;

/** Money moved between your own accounts over the period. With Pro, also by route. */
export default function TransfersWidget({ period, settings, admin, onChange }) {
  const { onOpen } = useContext(HomeContext);
  const money = useMoney();
  const pro = usePro();
  const [editing, setEditing] = useState(false);
  const family = admin && settings.scope === 'family';
  // A saved route summary shows the Free view without Pro.
  const routes = Boolean(pro) && settings.routes;
  const { data, error } = useAnswer(`${period} ${family} ${routes}`, () => {
    const { date_from, date_to } = periodFilters(period);
    const by = routes ? 'route' : undefined;
    return getTransfers({ date_from, date_to, everyone: family, limit: LATEST, by });
  });
  const open = (item) =>
    onOpen('transactions', {
      transactionId: item.id,
      accountId: item.from_account_id,
      date: item.date,
      everyone: family,
    });

  return (
    <Widget
      icon="arrow-left-right"
      title="Transfers"
      subtitle={[family && 'Family', periodLabel(period)].filter(Boolean).join(' · ')}
      className={`sized-list size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      <WidgetBody
        error={error}
        loading={!data}
        empty={data?.items.length === 0}
        icon="arrow-left-right"
        none="No transfers between your accounts in this period."
      >
        {data?.totals.map((total) => (
          <p key={total.currency} className="balance-total">
            <small className="muted">Moved · {total.currency}</small>
            <strong>{money(total.amount_minor, total.currency)}</strong>
          </p>
        ))}
        {routes && data && (
          <>
            <h3 className="widget-part">By route</h3>
            <RouteList routes={data.routes} money={money} />
            <h3 className="widget-part">Latest</h3>
          </>
        )}
        {data && <TransferList items={data.items} money={money} onOpen={open} />}
      </WidgetBody>
      {editing && (
        <TransfersSettings
          {...{ settings, admin, pro, onChange }}
          onClose={() => setEditing(false)}
        />
      )}
    </Widget>
  );
}
