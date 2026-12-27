import { useCallback, useEffect, useState } from 'react';

/**
 * A choice about the window that Python remembers for each profile.
 *
 * @param {(profile: string | null) => Promise<unknown>} load
 * @param {(value: unknown, profile: string | null) => Promise<unknown>} save
 * @param {unknown[]} choices The values allowed; the first one is used until another is read.
 * @param {string | null} profile Who is signed in, or null before sign-in.
 * @param {(saved: unknown) => boolean} [accepts] For a value that is not one of the choices.
 * @returns {[any, (next: unknown) => void]}
 */
export function usePreference(load, save, choices, profile, accepts) {
  const [value, setValue] = useState(choices[0]);

  useEffect(() => {
    let stale = false;
    load(profile)
      .then((saved) => {
        if (!stale && (accepts ? accepts(saved) : choices.includes(saved))) setValue(saved);
      })
      .catch(() => {});
    return () => {
      stale = true;
    };
    // The choices are the same on every render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [load, profile]);

  const choose = useCallback(
    (next) => {
      setValue(next);
      // Not being able to save only means the choice lasts for this run.
      save(next, profile).catch(() => {});
    },
    [save, profile],
  );

  return [value, choose];
}
