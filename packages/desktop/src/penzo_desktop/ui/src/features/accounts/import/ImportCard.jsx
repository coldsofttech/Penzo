import Icon from '../../../shared/components/Icon/Icon.jsx';

/**
 * A titled card of the import. When `collapsible` it is an accordion that `open` and `onToggle`
 * control, and its `actions` move inside it, as a heading that opens cannot hold buttons.
 */
export default function ImportCard(props) {
  const { title, help, actions, collapsible, open, onToggle, className = '', children } = props;
  const heading = (
    <div>
      <h2>{title}</h2>
      <p>{help}</p>
    </div>
  );
  if (!collapsible) {
    return (
      <div className={`import-card ${className}`}>
        <div className="import-card-head">
          {heading}
          {actions}
        </div>
        {children}
      </div>
    );
  }
  return (
    <details
      className={`import-card import-accordion ${className}`}
      open={open}
      onToggle={(event) => onToggle(event.currentTarget.open)}
    >
      <summary className="import-card-head">
        {heading}
        <Icon name="chevron-down" />
      </summary>
      {actions && <div className="import-card-actions">{actions}</div>}
      {children}
    </details>
  );
}
