import { useEffect, useRef, useState } from 'react';

/**
 * The read or save in progress, if any. `track` runs a task that takes `signal` and
 * `onProgress`; `cancel` aborts it, as does leaving the page.
 */
export function useJob() {
  const [job, setJob] = useState(null);
  const controller = useRef(null);
  useEffect(() => () => controller.current?.abort(), []);

  const track = async (label, task) => {
    controller.current = new AbortController();
    setJob({ label, done: 0, total: 0 });
    try {
      return await task({
        signal: controller.current.signal,
        onProgress: (progress) => setJob({ label, ...progress }),
      });
    } finally {
      controller.current = null;
      setJob(null);
    }
  };

  return { job, track, cancel: () => controller.current?.abort() };
}
