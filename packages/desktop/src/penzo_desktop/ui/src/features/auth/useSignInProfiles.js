import { useEffect, useState } from 'react';
import { listSignInProfiles } from '../../api/families/index.js';
import { useAction } from '../../hooks/useAction.js';

/** The profiles of the chosen family, and the one chosen. A family's only profile is preselected. */
export function useSignInProfiles(familyId) {
  const [loaded, setLoaded] = useState({ familyId: '', profiles: [] });
  const [chosen, setSelected] = useState('');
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

  const profiles = loaded.familyId === familyId ? loaded.profiles : [];
  const only = profiles.length === 1 ? profiles[0].id : '';
  const selected = profiles.some((one) => one.id === chosen) ? chosen : only;

  return { profiles, selected, setSelected, error };
}
