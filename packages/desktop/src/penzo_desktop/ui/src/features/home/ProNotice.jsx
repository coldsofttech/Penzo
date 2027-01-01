import Icon from '../../shared/components/Icon/Icon.jsx';

/** A slim notice that what was chosen in a widget's settings needs Pro. */
export default function ProNotice({ message }) {
  return (
    <p className="pro-notice" role="alert">
      <Icon name="star-fill" />
      <span>{message}</span>
    </p>
  );
}
