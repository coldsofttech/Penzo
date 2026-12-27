export const TYPE_LABELS = ['Adult', 'Junior'];
export const STATUS_LABELS = ['Active', 'Archived', 'Read-only'];

const typeLabel = (profile) => TYPE_LABELS[profile.type === 'junior' ? 1 : 0];

const statusLabel = (profile) => {
  const [active, archived, readOnly] = STATUS_LABELS;
  if (profile.archived_at) return archived;
  return profile.read_only ? readOnly : active;
};

/** A profile with what a list shows about it, and sorts and filters by. */
export const profileRow = (profile) => ({
  profile,
  values: { name: profile.name, type: typeLabel(profile), status: statusLabel(profile) },
});

export const canEdit = (profile) => !profile.archived_at && !profile.read_only;
