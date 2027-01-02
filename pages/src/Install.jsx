import Section from './Section.jsx';
import { RELEASES } from './links.js';

export default function Install() {
  return (
    <Section id="install" icon="download" title="Install" summary="Windows 11">
      <ol className="site-card site-steps">
        <li>
          Download the Windows setup, or the portable zip, from the{' '}
          <a href={RELEASES}>releases page</a>.
        </li>
        <li>
          Check the file against its checksum in <code>SHA256SUMS.txt</code>.
        </li>
        <li>Run setup, accept the licence and install for yourself or for everyone.</li>
        <li>Open Penzo and create your family. You become its admin.</li>
      </ol>
      <p className="muted">
        The window uses the Microsoft Edge WebView2 runtime, already present on current Windows.
        Setup installs it if it is missing. Developers can use the library with{' '}
        <code>pip install Penzo</code> (Python 3.11 or newer).
      </p>
    </Section>
  );
}
