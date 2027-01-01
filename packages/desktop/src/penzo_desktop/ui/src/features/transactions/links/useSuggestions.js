import { useState } from 'react';
import { getTransferSuggestions } from '../../../api/links/index.js';
import { useAnswer } from '../../home/useAnswer.js';

/** The suggested transfers. `data` is null while loading; `reload` asks again. */
export function useSuggestions() {
  const [turn, setTurn] = useState(0);
  const answer = useAnswer(`suggestions ${turn}`, getTransferSuggestions);
  // The last answer stays on screen while the next is fetched.
  const [last, setLast] = useState(null);
  if (answer.data && answer.data !== last) setLast(answer.data);
  return { data: last, error: answer.error, reload: () => setTurn((n) => n + 1) };
}
