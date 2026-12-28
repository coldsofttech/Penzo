import { request } from '../core/index.js';

const JOBS = '/api/v1/importers/jobs';
const CANCELLED = 'The import was cancelled. Nothing was saved.';

/** Wait `ms`, or until `signal` aborts. */
const pause = (ms, signal) =>
  new Promise((resolve) => {
    const done = () => {
      clearTimeout(timer);
      signal?.removeEventListener('abort', done);
      resolve();
    };
    const timer = setTimeout(done, ms);
    signal?.addEventListener('abort', done);
  });

/**
 * Run a `read` or `commit` job to its end and return its result. Aborting `signal` asks the job
 * to stop; one that had already finished still returns its result.
 */
export async function runJob(kind, details, { signal, onProgress, interval = 250 } = {}) {
  let job = await request(`${JOBS}/${kind}`, 'POST', details);
  let asked = false;
  while (job.state === 'running') {
    onProgress?.({ done: job.done, total: job.total });
    if (signal?.aborted && !asked) {
      asked = true;
      job = await request(`${JOBS}/${job.id}`, 'DELETE');
    } else {
      await pause(interval, asked ? undefined : signal);
      job = await request(`${JOBS}/${job.id}`);
    }
  }
  if (job.state === 'done') return job.result;
  throw new Error(job.state === 'cancelled' ? CANCELLED : job.error);
}
