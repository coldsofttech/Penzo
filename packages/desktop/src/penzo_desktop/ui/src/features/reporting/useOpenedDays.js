import { addDays } from '../../shared/components/DateField/dates.js';
import { useOpened } from './useOpened.js';

const itself = (day) => day;

/** Which days of the calendar's week, starting on `first`, are open. */
export function useOpenedDays(first, everyone) {
  const days = Array.from({ length: 7 }, (_, at) => addDays(first, at));
  return useOpened(`${first} ${everyone}`, days, itself);
}
