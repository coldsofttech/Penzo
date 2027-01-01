import Section from './Section.jsx';
import { ISSUES } from './links.js';

export default function Privacy() {
  return (
    <Section icon="shield-lock" title="Privacy" summary="Last updated 1 January 2027">
      <h2>Your data stays with you</h2>
      <p>
        Penzo keeps your family’s data on your computer. We do not run a service that receives it,
        and the app has no analytics or advertising. Data is encrypted, except the names and
        pictures of profiles, which anyone who can reach your Penzo sees before signing in.
      </p>
      <h2>When Penzo uses the network</h2>
      <ul>
        <li>
          <strong>Update check.</strong> Penzo downloads a signed list of releases and bank formats
          from GitHub Pages. It sends nothing that identifies your computer. The admin can turn
          automatic checks off in Settings.
        </li>
        <li>
          <strong>Exchange rates (Pro).</strong> Only if you set a currency pair to Automatic, Penzo
          asks Frankfurter for rates, sending currency codes and dates.
        </li>
        <li>
          <strong>Remote (Pro).</strong> Only while you share Penzo, other devices reach it over
          your network, Tailscale or Cloudflared. Those services have their own privacy terms.
        </li>
      </ul>
      <h2>What you send us</h2>
      <p>
        If you report a problem, check any file or log before attaching it. GitHub issues are
        public.
      </p>
      <h2>This website</h2>
      <p>
        It sets no cookies and has no analytics. It remembers your light or dark choice in your
        browser. GitHub hosts it and may log visitors’ IP addresses.
      </p>
      <p>
        Questions? <a href={ISSUES}>Open an issue</a>.
      </p>
    </Section>
  );
}
