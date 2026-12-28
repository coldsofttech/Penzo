import { expect, test, vi } from 'vitest';
import { request } from '../core/index.js';
import { runJob } from './jobs.js';

vi.mock('../core/index.js', () => ({ request: vi.fn() }));

const running = { id: 'j', state: 'running', done: 1, total: 2 };

test('follows a job to its result, reporting progress', async () => {
  request.mockResolvedValueOnce(running).mockResolvedValueOnce({ state: 'done', result: 'ok' });
  const onProgress = vi.fn();
  await expect(runJob('commit', {}, { onProgress, interval: 0 })).resolves.toBe('ok');
  expect(onProgress).toHaveBeenCalledWith({ done: 1, total: 2 });
});

test('aborting cancels the job', async () => {
  request.mockReset();
  request.mockResolvedValueOnce(running).mockResolvedValueOnce({ state: 'cancelled' });
  const signal = AbortSignal.abort();
  await expect(runJob('commit', {}, { signal })).rejects.toThrow('Nothing was saved');
  expect(request).toHaveBeenLastCalledWith('/api/v1/importers/jobs/j', 'DELETE');
});
