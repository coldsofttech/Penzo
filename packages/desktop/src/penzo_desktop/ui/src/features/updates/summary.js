/** What a check found, in words. An empty list means everything is up to date. */
export function updateSummary(feed) {
  const lines = [];
  const names = [...new Set(feed.profiles.map((p) => `${p.name} (${p.country})`))];
  if (names.length) lines.push(`Bank profiles: ${names.join(', ')}`);
  if (feed.release_version) lines.push(`Penzo ${feed.release_version} is available`);
  return lines;
}
