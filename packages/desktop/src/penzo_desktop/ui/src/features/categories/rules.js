export const ruleName = (rule) => `Rule for ${rule.merchant ?? rule.text}`;

/** The conditions of a rule in words. */
export function ruleSummary(rule, accounts) {
  const account = accounts.find((each) => each.id === rule.account_id);
  return [
    rule.merchant && `merchant is ${rule.merchant}`,
    rule.text && `contains "${rule.text}"`,
    rule.min_amount && `at least ${rule.min_amount}`,
    rule.max_amount && `at most ${rule.max_amount}`,
    account && `in ${account.name}`,
  ]
    .filter(Boolean)
    .join(', ');
}
