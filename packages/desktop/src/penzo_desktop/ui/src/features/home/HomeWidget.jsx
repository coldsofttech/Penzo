import AccountsWidget from './accounts/AccountsWidget.jsx';
import BalanceWidget from './BalanceWidget.jsx';
import ChartWidget from './ChartWidget.jsx';
import CurrencyWidget from './currency/CurrencyWidget.jsx';
import MissingWidget from './missing/MissingWidget.jsx';
import MoneyWidget from './money/MoneyWidget.jsx';
import NotificationsWidget from './notices/NotificationsWidget.jsx';
import RecentWidget from './recent/RecentWidget.jsx';
import RegularWidget from './RegularWidget.jsx';
import ReviewWidget from './review/ReviewWidget.jsx';
import SpendingWidget from './SpendingWidget.jsx';
import SummaryWidget from './summary/SummaryWidget.jsx';
import TransfersWidget from './transfers/TransfersWidget.jsx';
import UsageWidget from './usage/UsageWidget.jsx';
import { ViewContext } from './ViewContext.js';

// The page that has everything a widget lists, for those with one.
const VIEWS = new Map([
  ['balance', 'accounts'],
  ['accounts', 'accounts'],
  ['missing', 'accounts'],
  ['money', 'transactions'],
  ['spending', 'transactions'],
  ['summary', 'transactions'],
  ['chart', 'reporting'],
  ['recent', 'transactions'],
  ['transfers', 'transactions'],
  ['notifications', 'notifications'],
  ['regular_upcoming', 'regular-payments'],
  ['regular_changes', 'regular-payments'],
]);

/** What a widget shows. */
export default function HomeWidget(props) {
  return (
    <ViewContext value={VIEWS.get(props.widget.type)}>
      <Content {...props} />
    </ViewContext>
  );
}

function Content({ widget, period, admin, settings, onChange }) {
  const { type, title } = widget;
  const shared = { admin, settings, onChange };
  if (type === 'currency' || type === 'net_worth')
    return <CurrencyWidget {...{ type, title, period }} {...shared} />;
  if (type === 'money') return <MoneyWidget {...{ title, period }} {...shared} />;
  if (type === 'chart') return <ChartWidget {...{ period }} {...shared} />;
  if (type === 'summary') return <SummaryWidget {...{ period }} {...shared} />;
  if (type === 'spending') return <SpendingWidget {...{ period }} {...shared} />;
  if (type === 'balance') return <BalanceWidget {...shared} />;
  if (type === 'accounts') return <AccountsWidget {...{ period }} {...shared} />;
  if (type === 'recent') return <RecentWidget {...shared} />;
  if (type === 'transfers') return <TransfersWidget {...{ period }} {...shared} />;
  if (type === 'missing') return <MissingWidget {...{ settings, onChange }} />;
  if (type === 'regular_upcoming' || type === 'regular_changes') {
    const slot = type.replace('_', '-');
    return <RegularWidget {...{ slot, title, settings, onChange }} icon={widget.icon} />;
  }
  if (type === 'review') return <ReviewWidget {...{ settings, onChange }} />;
  if (type === 'notifications') return <NotificationsWidget {...shared} />;
  return <UsageWidget {...{ settings, onChange }} />;
}
