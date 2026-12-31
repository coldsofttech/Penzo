import AccountsScreen from './features/accounts/AccountsScreen.jsx';
import Home from './features/home/Home.jsx';
import NotificationsScreen from './features/notifications/NotificationsScreen.jsx';
import CategoriesScreen from './features/categories/CategoriesScreen.jsx';
import PlansScreen from './features/plans/PlansScreen.jsx';
import MerchantsScreen from './features/categories/MerchantsScreen.jsx';
import RulesScreen from './features/categories/RulesScreen.jsx';
import InstitutionsScreen from './features/institutions/InstitutionsScreen.jsx';
import RegularScreen from './features/regular/RegularScreen.jsx';
import RemoteScreen from './features/remote/RemoteScreen.jsx';
import ReportingScreen from './features/reporting/ReportingScreen.jsx';
import ProfilesScreen from './features/profiles/ProfilesScreen.jsx';
import SettingsScreen from './features/settings/SettingsScreen.jsx';
import Skeleton from './shared/components/Skeleton/Skeleton.jsx';
import TransactionsScreen from './features/transactions/TransactionsScreen.jsx';

// The views that open Settings on a tab of its own.
const SETTINGS_TAB = new Map([
  ['updates', 'about'],
  ['license', 'license'],
  ['help', 'help'],
]);

/** The page the menu has chosen. */
export default function AppScreen(props) {
  const { view, target, session, own, notices, accountsView, pageSize } = props;
  const { moneyColours, onMoneyColours, onSession, onAccountsView, onPageSize, onOpen } = props;
  if (view === 'plans' && session.is_admin) {
    return <PlansScreen onViewLicense={() => onOpen('license')} />;
  } else if (view === 'remote') {
    return <RemoteScreen onBack={() => onOpen('home')} />;
  } else if (['settings', 'updates', 'license', 'help'].includes(view)) {
    return (
      <SettingsScreen
        session={session}
        onSession={onSession}
        accountsView={accountsView}
        onAccountsView={onAccountsView}
        pageSize={pageSize}
        onPageSize={onPageSize}
        moneyColours={moneyColours}
        onMoneyColours={onMoneyColours}
        initialTab={SETTINGS_TAB.get(view)}
      />
    );
  } else if (view === 'accounts') {
    return (
      <AccountsScreen
        session={session}
        view={accountsView}
        pageSize={pageSize}
        onSaved={notices.refresh}
        onOpen={onOpen}
        openId={target?.accountId}
      />
    );
  } else if (view === 'regular-payments') {
    return <RegularScreen pageSize={pageSize} onBack={() => onOpen('home')} />;
  } else if (view === 'transactions') {
    return <TransactionsScreen session={session} pageSize={pageSize} target={target} />;
  } else if (view === 'reporting') {
    return (
      <ReportingScreen
        admin={session.is_admin}
        mainCurrency={session.main_currency}
        weekStartDay={session.week_start_day}
      />
    );
  } else if (view === 'notifications') {
    return (
      <NotificationsScreen
        items={notices.items}
        unread={notices.unread}
        profile={session.profile_id}
        pageSize={pageSize}
        onOpen={onOpen}
        onRead={notices.read}
        onReadAll={notices.readAll}
      />
    );
  } else if (view === 'institutions' || (view === 'pending' && session.is_admin)) {
    return (
      <InstitutionsScreen
        session={session}
        view={accountsView}
        pageSize={pageSize}
        initialTab={view === 'pending' ? 'pending' : 'all'}
        onReviewed={notices.refresh}
      />
    );
  } else if (view === 'merchants' || view === 'merchant-pending') {
    const shared = { session, pageSize, view: accountsView };
    const initialTab = view === 'merchants' ? 'all' : 'pending';
    // Keyed, so Review opens the pending list even from the Merchants page.
    return (
      <MerchantsScreen key={view} {...shared} {...{ initialTab }} onReviewed={notices.refresh} />
    );
  } else if (view === 'categories' || view === 'category-pending') {
    return (
      <CategoriesScreen
        {...{ session, pageSize }}
        view={accountsView}
        initialTab={view === 'categories' ? 'categories' : 'pending'}
        onReviewed={notices.refresh}
      />
    );
  } else if (view === 'category-rules' || (view === 'rule-pending' && session.is_admin)) {
    const back = () => onOpen('categories');
    return (
      <RulesScreen
        key={view}
        {...{ session, pageSize }}
        view={accountsView}
        initialTab={view === 'rule-pending' ? 'pending' : 'rules'}
        onReviewed={notices.refresh}
        onBack={back}
      />
    );
  } else if (view === 'profiles' || view === 'my-profile') {
    const mine = view === 'my-profile';
    return <ProfilesScreen {...{ session, pageSize, mine }} view={accountsView} />;
  } else if (own.profile) {
    const family = { familyName: session.family.name, admin: session.is_admin };
    family.mainCurrency = session.main_currency;
    const links = { notices: notices.items, onRead: notices.read, onOpen };
    return <Home profile={own.profile} profileId={session.profile_id} {...family} {...links} />;
  } else {
    return own.error ? <p role="alert">{own.error}</p> : <Skeleton />;
  }
}
