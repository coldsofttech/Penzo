// Wording for the engine's running-balance check, shared by the review screen and the result.
import { formatMoney } from './review.js';

export function balanceText({ status, line, difference_minor: difference }, currency) {
  if (status === 'failed') {
    return `Does not add up at line ${line}, out by ${formatMoney(Math.abs(difference), currency)}`;
  }
  if (status === 'incomplete') return 'Could not check: an amount was not read';
  return status === 'passed' ? 'Passed' : 'Not checked: the file has no balances';
}
