import Icon from '@app/shared/components/Icon/Icon.jsx';
import Section from './Section.jsx';
import { FEATURES } from './content.js';

export default function Features() {
  return (
    <Section id="features" icon="stars" title="Features" summary="What Penzo does for you">
      <ul className="site-grid">
        {FEATURES.map(([icon, title, text]) => (
          <li key={title} className="site-card">
            <span className="account-icon">
              <Icon name={icon} />
            </span>
            <h2>{title}</h2>
            <p className="muted">{text}</p>
          </li>
        ))}
      </ul>
    </Section>
  );
}
