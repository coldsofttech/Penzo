import Icon from '../../../shared/components/Icon/Icon.jsx';

/** A button that shows only an icon; `label` names it, on hover and to screen readers. */
export default function IconButton({ icon, label, type = 'button', ...props }) {
  return (
    <button type={type} aria-label={label} title={label} {...props}>
      <Icon name={icon} />
    </button>
  );
}
