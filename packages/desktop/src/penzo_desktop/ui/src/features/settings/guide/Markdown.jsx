import Icon from '../../../shared/components/Icon/Icon.jsx';
import { guideImageUrl } from '../../../api/guides/index.js';
import { groupBlocks } from './groupBlocks.js';
import { inline } from './inline.jsx';

function Block({ block, source }) {
  if (block.kind === 'heading') {
    const Heading = block.level === 2 ? 'h3' : 'h4';
    return <Heading>{inline(block.text)}</Heading>;
  }
  if (block.kind === 'image') {
    return <img src={guideImageUrl(source, block.name)} alt={block.alt} loading="lazy" />;
  }
  if (block.items) {
    const List = block.kind === 'numbers' ? 'ol' : 'ul';
    return (
      <List>
        {block.items.map((item) => (
          <li key={item}>{inline(item)}</li>
        ))}
      </List>
    );
  }
  if (block.kind === 'note') {
    return (
      <p className="guide-note">
        <Icon name="info-circle" />
        <span>{inline(block.text)}</span>
      </p>
    );
  }
  return <p>{inline(block.text)}</p>;
}

/** The blocks one source wrote; its pictures are fetched from that source. */
export function Markdown({ blocks, source }) {
  // The blocks of a fixed text never move, so their place names them.
  return groupBlocks(blocks).map((group, at) => {
    const content = group.blocks.map((block, index) => (
      <Block key={index} block={block} source={source} />
    ));
    return group.section ? (
      <div key={at} className="guide-block">
        {content}
      </div>
    ) : (
      <div key={at}>{content}</div>
    );
  });
}
