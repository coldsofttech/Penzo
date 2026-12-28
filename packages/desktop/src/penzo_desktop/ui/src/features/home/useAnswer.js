import { useEffect, useRef, useState } from 'react';

/**
 * What `load` answers, asked again when `key` changes: `data` is null while loading. A null
 * `key` asks for nothing.
 */
export function useAnswer(key, load) {
  const [answer, setAnswer] = useState({ key: null, data: null, error: '' });
  const latest = useRef(load);
  useEffect(() => {
    latest.current = load;
  });
  useEffect(() => {
    if (key === null) return undefined;
    let current = true;
    latest.current().then(
      (data) => current && setAnswer({ key, data, error: '' }),
      (failed) => current && setAnswer({ key, data: null, error: failed.message }),
    );
    return () => {
      current = false;
    };
  }, [key]);
  return answer.key === key ? answer : { data: null, error: '' };
}
