import { logUiError } from '../api/core/index.js';

/**
 * Tell Python the page crashed. Only the kind of error and the component are sent: a message
 * could repeat what the family typed.
 *
 * @param {Error} error
 * @param {string} [componentStack]
 */
export function logCrash(error, componentStack = '') {
  const where = componentStack.trim().split('\n')[0] ?? '';
  logUiError(error?.name ?? 'Error', where).catch(() => {});
}
