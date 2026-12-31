import { renderHook, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { useRegularLinks } from './useRegularLinks.jsx';

const screen = vi.hoisted(() => ({ addon: null }));
vi.mock('../../shared/components/AddonSlot/useAddon.js', () => ({
  useAddon: () => screen.addon,
}));

afterEach(() => {
  screen.addon = null;
  vi.unstubAllGlobals();
});

const ROW = { id: 't1', editable: true, amount_minor: -500, account_id: 'a1' };

/** Renders the hook as if an add-on screen were there and the server answered with `status`. */
function answered(status) {
  screen.addon = {};
  const fetched = vi.fn(async () => Response.json({ detail: 'No.' }, { status }));
  vi.stubGlobal('fetch', fetched);
  const onError = vi.fn();
  const { result } = renderHook(() => useRegularLinks(0, onError));
  return { fetched, onError, result };
}

it('offers no linking without the Pro add-on', () => {
  const { result } = renderHook(() => useRegularLinks(0, () => {}));

  expect(result.current.actionFor(ROW)).toBeNull();
});

it('asks for the links with a body, which the server requires', async () => {
  const { fetched } = answered(403);

  await waitFor(() => expect(fetched).toHaveBeenCalled());
  expect(fetched.mock.calls[0][1].body).toBe('{}');
});

it('stays quiet when there is no licence', async () => {
  const { fetched, onError, result } = answered(403);

  await waitFor(() => expect(fetched).toHaveBeenCalled());
  await new Promise((done) => setTimeout(done));
  expect(onError).not.toHaveBeenCalled();
  expect(result.current.actionFor(ROW)).toBeNull();
});

it('reports any other failure to load', async () => {
  const { onError } = answered(422);

  await waitFor(() => expect(onError).toHaveBeenCalled());
  expect(onError.mock.calls[0][0].message).toBe('No.');
});
