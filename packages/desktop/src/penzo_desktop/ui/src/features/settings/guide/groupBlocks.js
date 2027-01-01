/** Blocks that stand on their own, even when they follow a heading's text. */
const ALONE = new Set(['note', 'image']);

/** Each `##` heading with what follows it as one group; the rest stay on their own. */
export function groupBlocks(blocks) {
  const groups = [];
  let section = null;
  for (const block of blocks) {
    if (block.kind === 'heading' && block.level === 2) {
      section = [block];
      groups.push({ section: true, blocks: section });
    } else if (section && !ALONE.has(block.kind)) {
      section.push(block);
    } else {
      section = null;
      groups.push({ section: false, blocks: [block] });
    }
  }
  return groups;
}
