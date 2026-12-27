/** The icons with every word of `query` in their name or search words; unlocked ones first. */
export function searchIcons(icons, query) {
  const words = query.trim().toLocaleLowerCase().split(/\s+/);
  const found = icons.filter(({ name, categories, tags }) => {
    const text = [name, ...categories, ...tags].join(' ').toLocaleLowerCase();
    return words.every((word) => text.includes(word));
  });
  return [...found.filter((icon) => !icon.locked), ...found.filter((icon) => icon.locked)];
}
