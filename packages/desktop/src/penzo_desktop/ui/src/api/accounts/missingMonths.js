import { runAddonAction } from '../addons/index.js';

// Pro: the months an account has no statement for.
export const getMissingMonths = (accountId) =>
  runAddonAction('statements.missing-months', { account_id: accountId });
/** The same for each of the profile's accounts that has any. */
export const getAllMissingMonths = () => runAddonAction('statements.missing-months-all', {});
export const dismissMonth = (accountId, month, dismissed) =>
  runAddonAction('statements.dismiss-month', { account_id: accountId, month, dismissed });
/** The profile's choice. Given a `mode`, saves it first. */
export const missingMonthsMode = (mode) =>
  runAddonAction('statements.missing-months-mode', mode ? { mode } : {});
