import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';

/** The frame every home page widget sits in. */
export default function Widget({
  icon,
  title,
  subtitle,
  onBack,
  onSettings,
  className = '',
  children,
}) {
  return (
    <section className={`card widget ${className}`} aria-label={title}>
      <header className="widget-header">
        <CardHeading icon={icon} title={title} help={subtitle} onBack={onBack} />
        <button
          type="button"
          className="widget-menu"
          aria-label={`${title} settings`}
          onClick={onSettings}
        >
          <Icon name="three-dots-vertical" />
        </button>
      </header>
      {children}
    </section>
  );
}
