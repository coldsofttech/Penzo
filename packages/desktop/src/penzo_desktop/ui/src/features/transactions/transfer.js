/** The shipped Transfers category and its subcategories. */
export function transferIds(categories) {
  const top = categories.find((each) => !each.parent_id && each.system && each.type === 'excluded');
  const ids = categories.filter((each) => top && (each.id === top.id || each.parent_id === top.id));
  return new Set(ids.map((each) => each.id));
}

/** The category a new transfer starts in. */
export function defaultTransferId(categories) {
  const ids = transferIds(categories);
  const own = categories.find((each) => ids.has(each.id) && each.name === 'Between my accounts');
  return own?.id ?? [...ids][0] ?? '';
}

const named = (categories, name) => {
  const ids = transferIds(categories);
  return categories.find((each) => ids.has(each.id) && each.name === name)?.id;
};

/** The category that follows from where the money went. Card payments stays if chosen. */
export function categoryFor(categories, account, merchant, current) {
  const usual = defaultTransferId(categories);
  const card = named(categories, 'Card payments');
  if (account?.owner_name) return named(categories, 'Between family accounts') ?? usual;
  if (current && current === card) return current;
  if (!account && merchant) return named(categories, 'Sent to or from others') ?? usual;
  return usual;
}

/** Whether the transaction being edited is a transfer. */
export const isTransfer = (transaction, categories) =>
  Boolean(transaction?.transfer_id) || transferIds(categories).has(transaction?.category_id);

/** Linked to an account this profile cannot list, so the link is left as it is. */
export const isHiddenLink = (transaction) =>
  Boolean(transaction?.transfer_id) && !transaction.transfer_account_id;

/** "To Savings" or "From Everyday", for a transfer whose other account is known. */
export const transferTitle = (moneyIn, name) => name && `${moneyIn ? 'From' : 'To'} ${name}`;
