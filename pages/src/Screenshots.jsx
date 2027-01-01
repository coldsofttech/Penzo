import Section from './Section.jsx';
import { useDocumentTheme } from './useDocumentTheme.js';
import { SCREENSHOTS } from './content.js';

export default function Screenshots() {
  const theme = useDocumentTheme();
  return (
    <Section id="screenshots" icon="window" title="Screenshots" summary="Shown with made-up data">
      <div className="site-shots">
        {SCREENSHOTS.map(([file, caption]) => (
          <figure key={file} className="site-card">
            <img
              src={`./screenshots/${file}-${theme}.png`}
              alt={caption}
              width="1280"
              height="800"
              loading="lazy"
            />
            <figcaption className="muted">{caption}</figcaption>
          </figure>
        ))}
      </div>
    </Section>
  );
}
