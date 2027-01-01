import { useEffect, useState } from 'react';
import { listSignInProfiles } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';

/** The profiles of the chosen family. */
export function useSignInProfiles(familyId) {
  const [loaded, setLoaded] = useState({ familyId: '', profiles: [] });
  const { run, error } = useAction();

  useEffect(() => {
    // A slow answer for a family no longer chosen is dropped.
    let current = true;
    run(async () => {
      const profiles = await listSignInProfiles(familyId);
      if (current) setLoaded({ familyId, profiles });
    });
    return () => {
      current = false;
    };
  }, [familyId, run]);

  return { profiles: loaded.familyId === familyId ? loaded.profiles : [], error };
}
