import Section from './Section.jsx';
import { REPOSITORY, ISSUES } from './links.js';

export default function Terms() {
  return (
    <Section icon="file-text" title="Terms" summary="Last updated 1 January 2027">
      <h2>The software</h2>
      <p>
        Penzo is open source under the{' '}
        <a href={`${REPOSITORY}/blob/main/LICENSE`}>Apache License 2.0</a>. Pro add-ons are separate
        and have their own licence terms.
      </p>
      <h2>No warranty</h2>
      <p>
        Penzo is provided as it is, without warranties, and coldsofttech is not liable for loss from
        using it, to the extent the law allows. Keep your own backups and your recovery key.
      </p>
      <h2>Not financial advice</h2>
      <p>
        Totals, categories and exchange rates are for information only. They can be wrong or differ
        from your bank’s. Check your statements before you rely on them.
      </p>
      <h2>Names and marks</h2>
      <p>
        Bank and company names belong to their owners. Naming them does not mean they endorse Penzo.
      </p>
      <p>
        Questions? <a href={ISSUES}>Open an issue</a>.
      </p>
    </Section>
  );
}
