/**
 * The small part of Markdown a guide uses: `##` and `###` headings, paragraphs, `-` and `1.`
 * lists, `>` notes and `![text](images/name.webp)` pictures. Anything else stays as plain text.
 */
const KINDS = [
  ['heading', /^(#{2,3}) +(.*)$/],
  ['image', /^!\[([^\]]*)\]\(images\/([a-z0-9_-]+\.webp)\)$/],
  ['bullets', /^- +(.*)$/],
  ['numbers', /^\d+\. +(.*)$/],
  ['note', /^> ?(.*)$/],
];

/** @param {string} line */
function read(line) {
  for (const [kind, pattern] of KINDS) {
    const match = pattern.exec(line);
    if (match) return { kind, match };
  }
  return { kind: 'text', match: [line, line] };
}

/** @param {string} source */
export function parseMarkdown(source) {
  const blocks = [];
  let open = null;
  for (const raw of source.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) {
      open = null;
      continue;
    }
    const { kind, match } = read(line);
    if (kind === 'heading') {
      blocks.push({ kind, level: match[1].length, text: match[2] });
      open = null;
    } else if (kind === 'image') {
      blocks.push({ kind, alt: match[1], name: match[2] });
      open = null;
    } else if (kind === 'bullets' || kind === 'numbers') {
      if (open?.kind !== kind) blocks.push((open = { kind, items: [] }));
      open.items.push(match[1]);
    } else if (open && (open.kind === kind || kind === 'text') && 'text' in open) {
      open.text += ` ${match[1]}`;
    } else if (open?.items && kind === 'text') {
      open.items[open.items.length - 1] += ` ${match[1]}`;
    } else {
      blocks.push((open = { kind, text: match[1] }));
    }
  }
  return blocks;
}
