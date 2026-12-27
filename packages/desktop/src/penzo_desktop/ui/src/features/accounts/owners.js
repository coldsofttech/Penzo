/**
 * The admin's view of the family's accounts: each named after its owner and marked as the
 * admin's own or not, with `me`, the admin's id and name.
 */
export function withOwners(accounts, profiles, admin) {
  const names = new Map(profiles.map((profile) => [profile.id, profile.name]));
  return {
    accounts: accounts.map((account) => ({
      ...account,
      owner: names.get(account.profile_id) ?? '',
      own: account.profile_id === admin,
    })),
    me: { id: admin, name: names.get(admin) ?? '' },
  };
}
