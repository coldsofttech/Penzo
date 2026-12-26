import { useEffect, useState } from 'react';
import { listProfiles, setProfileChangedListener } from '../../api/profiles/index.js';
import { useAction } from '../../hooks/useAction.js';

/**
 * The signed-in profile. It is read again when a profile is saved or `refresh` changes.
 *
 * @param {object | null} session
 * @param {string} refresh
 */
export function useOwnProfile(session, refresh) {
  const [profile, setProfile] = useState(null);
  const [saves, setSaves] = useState(0);
  const { run, error } = useAction();
  const id = session && !session.must_change_password ? session.profile_id : null;

  useEffect(() => setProfileChangedListener(() => setSaves((count) => count + 1)), []);

  useEffect(() => {
    if (!id) return;
    run(async () => setProfile((await listProfiles()).find((one) => one.id === id) ?? null));
  }, [id, refresh, saves, run]);

  // One left from an earlier sign-in is not shown.
  return { profile: profile?.id === id ? profile : null, error };
}
