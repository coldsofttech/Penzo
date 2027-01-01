import CardHeading from '../CardHeading/CardHeading.jsx';

/**
 * A card that deletes something: what happens on the left, the button on the right.
 * `title` also labels the button, and `children` follow, for banners and the confirm dialog.
 */
export default function DeleteCard({ title, help, points, disabled, onDelete, children }) {
  return (
    <section className="card delete-card" aria-label={title}>
      <div className="delete-card-body">
        <div>
          <CardHeading icon="trash" title={title} help={help} />
          <ul className="delete-card-points muted">
            {points.map((point) => (
              <li key={point}>{point}</li>
            ))}
          </ul>
        </div>
        <button type="button" className="button-danger" disabled={disabled} onClick={onDelete}>
          {title}
        </button>
      </div>
      {children}
    </section>
  );
}
