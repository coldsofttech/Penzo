import { useContext, useRef } from 'react';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { HomeContext } from './HomeContext.js';
import { useFit } from './useFit.js';
import { ViewContext } from './ViewContext.js';

/** The frame every home page widget sits in. Its content shows only what the box holds. */
export default function Widget({
  icon,
  title,
  subtitle,
  onBack,
  onSettings,
  className = '',
  footer,
  children,
}) {
  const { onOpen } = useContext(HomeContext);
  const view = useContext(ViewContext);
  const content = useRef(null);
  const clipped = useFit(content);
  return (
    <section className={`card widget ${className}`} aria-label={title}>
      <header className="widget-header">
        <CardHeading icon={icon} title={title} help={subtitle} onBack={onBack} />
        <div className="widget-actions">
          {clipped && view && (
            <button type="button" className="widget-all" onClick={() => onOpen(view)}>
              View all
            </button>
          )}
          <button
            type="button"
            className="widget-menu"
            aria-label={`${title} settings`}
            onClick={onSettings}
          >
            <Icon name="three-dots-vertical" />
          </button>
        </div>
      </header>
      <div ref={content} className="widget-content">
        {children}
      </div>
      {footer}
    </section>
  );
}
