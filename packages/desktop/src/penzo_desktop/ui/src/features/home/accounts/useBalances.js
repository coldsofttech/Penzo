import { getBalanceTrend, listAccounts } from '../../../api/accounts/index.js';
import { listProfiles } from '../../../api/profiles/index.js';
import { withOwners } from '../../accounts/owners.js';
import { periodFilters } from '../../transactions/periods.js';
import { useAnswer } from '../useAnswer.js';

/** The accounts, each with its owner's name when they are the family's. */
export function useOwnedAccounts(everyone) {
  return useAnswer(String(everyone), async () => {
    if (!everyone) return listAccounts(false);
    const [accounts, profiles] = await Promise.all([listAccounts(true), listProfiles()]);
    return withOwners(accounts, profiles).accounts;
  });
}

/** How each balance moved over the period, by account. Asked only when `wanted`. */
export function useTrends(wanted, period, everyone) {
  return useAnswer(wanted ? `${period} ${everyone}` : null, async () => {
    const { date_from, date_to } = periodFilters(period);
    const trends = await getBalanceTrend({ date_from, date_to, everyone });
    return new Map(trends.map((trend) => [trend.account_id, trend.points]));
  });
}
