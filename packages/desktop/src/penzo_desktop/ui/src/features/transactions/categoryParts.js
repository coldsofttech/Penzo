/**
 * Gives each row its category and subcategory apart. A category this profile
 * cannot list is split from the name the transaction carries, "Parent / Child".
 */
export function categoryParts(categories) {
  const byId = new Map(categories.map((each) => [each.id, each]));
  return (row) => {
    const own = byId.get(row.category_id);
    if (!own) {
      const [name, ...rest] = row.category_name.split(' / ');
      return { name, icon: 'tag', sub: rest.join(' / '), subIcon: 'tag' };
    }
    const parent = byId.get(own.parent_id);
    const top = parent ?? own;
    return {
      name: top.name,
      icon: top.icon ?? 'tag',
      sub: parent ? own.name : '',
      subIcon: own.icon ?? 'tag',
    };
  };
}
