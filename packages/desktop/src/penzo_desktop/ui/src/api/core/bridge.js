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
export const getAccountsView = (profile) => call('get_accounts_view', { profile });
export const setAccountsView = (view, profile) => call('set_accounts_view', { view, profile });
export const getAccountColumns = (profile) => call('get_account_columns', { profile });
export const setAccountColumns = (columns, profile) =>
  call('set_account_columns', { columns, profile });
