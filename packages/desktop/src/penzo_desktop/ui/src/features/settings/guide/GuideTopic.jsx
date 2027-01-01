import CardHeading from '../../../shared/components/CardHeading/CardHeading.jsx';
import { inline } from './inline.jsx';
import { Markdown } from './Markdown.jsx';
import { parseMarkdown } from './parseMarkdown.js';
import { topicIcon } from './topicIcons.js';

/** One help topic. Its opening paragraph is the line under the title. */
export function GuideTopic({ topic }) {
  const parts = topic.parts.map(({ source, body }) => ({ source, blocks: parseMarkdown(body) }));
  const opening = parts[0]?.blocks[0];
  const intro = opening?.kind === 'text' ? opening : null;
  if (intro) parts[0].blocks = parts[0].blocks.slice(1);
  return (
    <section className="card guide-article" aria-label={topic.title}>
      <CardHeading
        icon={topicIcon(topic.id)}
        title={topic.title}
        help={intro && inline(intro.text)}
      />
      {parts.map(({ source, blocks }) => (
        <Markdown key={source} blocks={blocks} source={source} />
      ))}
    </section>
  );
}
