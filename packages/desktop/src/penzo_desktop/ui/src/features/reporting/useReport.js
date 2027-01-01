import { useMoneyFlow } from '../home/money/useMoneyFlow.js';
import { useBreakdown } from './useBreakdown.js';
import { useOpened } from './useOpened.js';

/** What a period's overview shows, and which of its categories or merchants are open. */
export function useReport(period, everyone, by) {
  const flow = useMoneyFlow(period, everyone, undefined, true);
  const spending = useBreakdown(period, everyone, by);
  const listed = (flow.rows?.length && spending.rows) || [];
  const open = useOpened(`${period} ${everyone} ${by}`, listed);
  return { flow, spending, listed, ...open };
}
