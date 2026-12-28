import AccountsScreen from './features/accounts/AccountsScreen.jsx';
import Home from './features/home/Home.jsx';
import NotificationsScreen from './features/notifications/NotificationsScreen.jsx';
import CategoriesScreen from './features/categories/CategoriesScreen.jsx';
import MerchantsScreen from './features/categories/MerchantsScreen.jsx';
import InstitutionsScreen from './features/institutions/InstitutionsScreen.jsx';
import ProfilesScreen from './features/profiles/ProfilesScreen.jsx';
import SettingsScreen from './features/settings/SettingsScreen.jsx';
import Skeleton from './shared/components/Skeleton/Skeleton.jsx';
import TransactionsScreen from './features/transactions/TransactionsScreen.jsx';

/** The page the menu has chosen. */
export default function AppScreen(props) {
  const { view, session, own, notices, accountsView, pageSize } = props;
  const { moneyColours, onMoneyColours, onSession, onAccountsView, onPageSize, onOpen } = props;
  if (view === 'settings' || view === 'updates') {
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
        initialTab={view === 'updates' ? 'about' : undefined}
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
      />
    );
  } else if (view === 'transactions') {
    return <TransactionsScreen session={session} pageSize={pageSize} />;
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
  } else if (view === 'merchants') {
    const shared = { session, pageSize, view: accountsView };
    return <MerchantsScreen {...shared} onReviewed={notices.refresh} />;
  } else if (view === 'categories' || view === 'category-pending') {
    return (
      <CategoriesScreen
        {...{ session, pageSize }}
        view={accountsView}
        initialTab={view === 'categories' ? 'categories' : 'pending'}
        onReviewed={notices.refresh}
      />
    );
  } else if (view === 'profiles' || view === 'my-profile') {
    const mine = view === 'my-profile';
    return <ProfilesScreen {...{ session, pageSize, mine }} view={accountsView} />;
  } else if (own.profile) {
    return <Home profile={own.profile} familyName={session.family.name} admin={session.is_admin} />;
  } else {
    return own.error ? <p role="alert">{own.error}</p> : <Skeleton />;
  }
}
