import Icon from '@app/shared/components/Icon/Icon.jsx';
import Features from './Features.jsx';
import Install from './Install.jsx';
import Plans from './Plans.jsx';
import Screenshots from './Screenshots.jsx';
import { useDocumentTheme } from './useDocumentTheme.js';
import { RELEASES } from './links.js';

/** The introduction, then what Penzo does, how it looks, what it costs and how to get it. */
export default function Home() {
  const logo = useDocumentTheme() === 'dark' ? 'logo-full-dark' : 'logo-full';
  return (
    <>
      <section className="site-hero" aria-labelledby="intro">
        <img className="site-logo" src={`./${logo}.svg`} alt="Penzo" />
        <h1 id="intro">Your family’s money, made clear</h1>
        <p className="muted">
          Penzo brings your accounts and bank statements together, sorts your spending and shows
          where it goes. It runs on your Windows PC, and your data stays there.
        </p>
        <p className="site-actions">
          <a className="site-button site-button--accent" href={RELEASES}>
            <Icon name="download" />
            Download for Windows
          </a>
          <a className="site-button" href="#plans">
            Compare Free and Pro
          </a>
        </p>
      </section>
      <Features />
      <Screenshots />
      <Plans />
      <Install />
    </>
  );
}
