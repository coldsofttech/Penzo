import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';

/** The frame every home page widget sits in. */
export default function Widget({
  icon,
  title,
  subtitle,
  onBack,
  actions,
  className = '',
  children,
}) {
  return (
    <section className={`card widget ${className}`} aria-label={title}>
      <header className="widget-header">
        <CardHeading icon={icon} title={title} help={subtitle} onBack={onBack} />
        {actions}
      </header>
      {children}
    </section>
  );
}
