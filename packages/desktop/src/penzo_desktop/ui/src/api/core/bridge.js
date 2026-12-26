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
export const getTheme = () => call('get_theme');
export const setTheme = (theme) => call('set_theme', { theme });
export const logUiError = (name, where) => call('log_ui_error', { name, where });
