import { vi } from 'vitest';

/**
 * Fake the Python side. Each key is "METHOD path" and holds the JSON returned, or a function of
 * the request body that returns it. A `{ status, detail }` answer with status 400 or over fails.
 * Returns the calls made, as [key, body] pairs.
 */
export function mockApi(table) {
  const routes = new Map(Object.entries(table));
  const calls = [];
  vi.stubGlobal(
    'fetch',
    vi.fn(async (path, options = {}) => {
      const key = `${options.method ?? 'GET'} ${path}`;
      const body = options.body ? JSON.parse(options.body) : undefined;
      calls.push([key, body]);
      let answer = routes.has(key) ? routes.get(key) : { status: 404, detail: key };
      if (typeof answer === 'function') answer = answer(body);
      const status = answer?.status >= 400 ? answer.status : answer === null ? 204 : 200;
      const headers = new Map([['WWW-Authenticate', answer?.challenge]]);
      return { ok: status < 400, status, headers, json: async () => answer };
    }),
  );
  return calls;
}

export const FAMILY = { id: 'f1', name: 'Smith', is_primary: true };

export const PROFILE = {
  id: 'p1',
  name: 'Asha',
  type: 'adult',
  avatar: 'owl',
  tax_region: 'UK',
  date_of_birth: null,
  archived_at: null,
  read_only: false,
};

/** The answers needed to sign in and see the profile picker. */
export const signedInRoutes = (profiles = [PROFILE]) => ({
  'GET /api/v1/families': [FAMILY],
  'POST /api/v1/families/unlock': {
    token: 't',
    family: FAMILY,
    read_only: false,
    tax_region: 'UK',
  },
  'DELETE /api/v1/session': null,
  'GET /api/v1/profiles?include_archived=true': profiles,
  'GET /api/v1/profiles/due-for-adulthood': [],
  'GET /api/v1/avatars': ['fox', 'owl'],
});
