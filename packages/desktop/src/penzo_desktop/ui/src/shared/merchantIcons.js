/** The icon for no type, or for one Penzo no longer knows. */
export const NO_TYPE_ICON = 'tag';

export const merchantTypeIcon = (types, type) =>
  types.find((each) => each.key === type)?.icon ?? NO_TYPE_ICON;
