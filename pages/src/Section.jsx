import PageHeader from '@app/shared/components/PageHeader/PageHeader.jsx';

/** One part of a page, headed as the app heads its screens. */
export default function Section({ id, icon, title, summary, children }) {
  return (
    <section id={id} className="site-section" aria-label={title}>
      <PageHeader icon={icon} title={title} summary={summary} />
      {children}
    </section>
  );
}
