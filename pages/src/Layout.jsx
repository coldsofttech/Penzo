import Icon from '@app/shared/components/Icon/Icon.jsx';
import { useSiteTheme } from './useSiteTheme.js';
import { REPOSITORY } from './links.js';

const SECTIONS = [
  ['features', 'Features'],
  ['screenshots', 'Screenshots'],
  ['plans', 'Free vs Pro'],
  ['install', 'Install'],
];

/** The header and footer every page shares. */
export default function Layout({ children }) {
  const [theme, toggle] = useSiteTheme();
  const other = theme === 'dark' ? 'light' : 'dark';
  return (
    <>
      <header className="site-bar">
        <a className="site-brand" href="./index.html">
          <img src={theme === 'dark' ? './logo-dark.svg' : './logo.svg'} alt="" />
          Penzo
        </a>
        <nav aria-label="Site">
          {SECTIONS.map(([id, label]) => (
            <a key={id} href={`./index.html#${id}`}>
              {label}
            </a>
          ))}
          <a href={REPOSITORY}>GitHub</a>
        </nav>
        <button type="button" onClick={toggle} aria-label={`Use the ${other} theme`}>
          <Icon name={theme === 'dark' ? 'sun' : 'moon-stars'} />
        </button>
      </header>
      <main className="page site-page">{children}</main>
      <footer className="site-footer">
        <a href="./privacy.html">Privacy</a>
        <a href="./terms.html">Terms</a>
        <a href={REPOSITORY}>Source code</a>
        <span>© 2026 coldsofttech · Apache License 2.0</span>
      </footer>
    </>
  );
}
