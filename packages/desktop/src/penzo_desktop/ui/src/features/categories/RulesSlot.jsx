import { useEffect, useMemo, useRef } from 'react';
import { listAccounts } from '../../api/accounts/index.js';
import { runAddonAction } from '../../api/addons/index.js';
import { getMerchantTypes, merchantsApi, rulesApi } from '../../api/categories/index.js';
import { listProfiles } from '../../api/profiles/index.js';
import AddonSlot from '../../shared/components/AddonSlot/AddonSlot.jsx';

// What the rules screen may call. It is the same for every render.
const CALLS = {
  action: runAddonAction,
  merchants: () => merchantsApi.list(),
  merchantTypes: getMerchantTypes,
  profiles: listProfiles,
};

/** Where Pro's categorisation rules page shows. Without the add-on only `fallback` does. */
export default function RulesSlot({ fallback, onChanged, ...page }) {
  const { categories, admin, pageSize, pending, onReview, onBack } = page;
  // What waits for approval changes when a rule is added or removed. The newest callback is
  // kept, so the calls stay the same from one render to the next.
  const changed = useRef(onChanged);
  useEffect(() => {
    changed.current = onChanged;
  }, [onChanged]);
  const rules = useMemo(() => {
    const told =
      (call) =>
      async (...args) => {
        const result = await call(...args);
        changed.current?.();
        return result;
      };
    return { ...rulesApi, create: told(rulesApi.create), remove: told(rulesApi.remove) };
  }, []);
  const props = useMemo(
    () => ({
      ...{ categories, admin, pageSize, pending, onReview, onBack },
      ...CALLS,
      rules,
      // An admin's rules can name any profile's account.
      accounts: () => listAccounts(admin),
    }),
    [categories, admin, pageSize, pending, onReview, onBack, rules],
  );
  return <AddonSlot slot="category-rules" props={props} fallback={fallback} />;
}
