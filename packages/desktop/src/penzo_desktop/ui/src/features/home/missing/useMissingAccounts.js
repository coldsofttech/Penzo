import { useState } from 'react';
import { dismissMonth, getAllMissingMonths } from '../../../api/accounts/index.js';
import { getClosedMonths, setClosedMonths } from '../../../api/core/index.js';
import { useAction } from '../../../hooks/useAction.js';
import { useAnswer } from '../useAnswer.js';

async function load() {
  const { mode, accounts } = await getAllMissingMonths();
  // Only a warning can be closed. Where nothing can be remembered, it just shows.
  const closed = await Promise.all(
    accounts.map(({ account_id }) =>
      mode === 'warn' ? getClosedMonths(account_id).catch(() => []) : [],
    ),
  );
  return {
    mode,
    accounts: accounts.map((each, at) => ({ ...each, closed: closed[at] ?? [] })),
  };
}

/** Each account's missing months, and what can be done about them. */
export function useMissingAccounts() {
  const { data, error } = useAnswer('missing-accounts', load);
  // What was changed here since the report arrived, by account.
  const [changed, setChanged] = useState(() => new Map());
  const action = useAction();

  const change = (accountId, changes) =>
    setChanged((now) => new Map(now).set(accountId, { ...now.get(accountId), ...changes }));
  const report = data && {
    ...data,
    accounts: data.accounts.map((each) => ({ ...each, ...changed.get(each.account_id) })),
  };
  const dismiss = (accountId, month) =>
    action.run(async () => {
      const { missing } = await dismissMonth(accountId, month, true);
      change(accountId, { missing });
    });
  const close = (accountId, months) => {
    change(accountId, { closed: months });
    action.run(() => setClosedMonths(accountId, months));
  };

  return { report, error: error || action.error, dismiss, close };
}
