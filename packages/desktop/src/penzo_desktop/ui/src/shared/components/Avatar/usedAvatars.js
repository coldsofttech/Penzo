/** The avatars of every profile but `ownId`, each with the names of who uses it. */
export function usedAvatars(profiles, ownId) {
  const used = new Map();
  for (const { id, name, avatar } of profiles) {
    if (id === ownId) continue;
    used.set(avatar, used.has(avatar) ? `${used.get(avatar)}, ${name}` : name);
  }
  return used;
}
