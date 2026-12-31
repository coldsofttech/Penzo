import { request } from './api.js';

/**
 * Run a native action registered in Python.
 *
 * @param {string} action
 * @param {object} [args]
 */
async function call(action, args = {}) {
  const answer = await request(`/api/bridge/${action}`, 'POST', args);
  if (!answer.available) throw new Error(answer.reason || 'Not available here');
  return answer.result;
}

export const appInfo = () => call('app_info');
export const getTheme = (profile) => call('get_theme', { profile });
export const setTheme = (theme, profile) => call('set_theme', { theme, profile });
export const getRailExpanded = (profile) => call('get_rail_expanded', { profile });
export const setRailExpanded = (expanded, profile) =>
  call('set_rail_expanded', { expanded, profile });
export const logUiError = (name, where) => call('log_ui_error', { name, where });
export const getHomeWidgets = (profile) => call('get_home_widgets', { profile });
export const setHomeWidgets = (widgets, profile) => call('set_home_widgets', { widgets, profile });
export const getAccountsView = (profile) => call('get_accounts_view', { profile });
export const setAccountsView = (view, profile) => call('set_accounts_view', { view, profile });
export const getMoneyColours = (profile) => call('get_money_colours', { profile });
export const setMoneyColours = (colours, profile) =>
  call('set_money_colours', { colours, profile });
export const getAccountsScope = (profile) => call('get_accounts_scope', { profile });
export const setAccountsScope = (scope, profile) => call('set_accounts_scope', { scope, profile });
export const getAccountColumns = (profile) => call('get_account_columns', { profile });
export const setAccountColumns = (columns, profile) =>
  call('set_account_columns', { columns, profile });
export const getTransactionColumns = (profile) => call('get_transaction_columns', { profile });
export const setTransactionColumns = (columns, profile) =>
  call('set_transaction_columns', { columns, profile });
export const getMerchantColumns = (profile) => call('get_merchant_columns', { profile });
export const setMerchantColumns = (columns, profile) =>
  call('set_merchant_columns', { columns, profile });
export const getCategoryColumns = (profile) => call('get_category_columns', { profile });
export const setCategoryColumns = (columns, profile) =>
  call('set_category_columns', { columns, profile });
export const getInstitutionColumns = (profile) => call('get_institution_columns', { profile });
export const getNotificationColumns = (profile) => call('get_notification_columns', { profile });
export const setNotificationColumns = (columns, profile) =>
  call('set_notification_columns', { columns, profile });
export const getProfileColumns = (profile) => call('get_profile_columns', { profile });
export const setProfileColumns = (columns, profile) =>
  call('set_profile_columns', { columns, profile });
export const getPageSize = (profile) => call('get_page_size', { profile });
export const setPageSize = (size, profile) => call('set_page_size', { size, profile });
export const setInstitutionColumns = (columns, profile) =>
  call('set_institution_columns', { columns, profile });
export const getClosedMonths = (account) => call('get_closed_months', { account });
export const setClosedMonths = (account, months) => call('set_closed_months', { account, months });
