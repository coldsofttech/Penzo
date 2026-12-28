import Icon from '../../shared/components/Icon/Icon.jsx';

const ARROWS = ['ArrowLeft', 'ArrowUp', 'ArrowRight', 'ArrowDown'];

/** A widget's place on the grid. While editing it shakes, and can be dragged or removed. */
export default function WidgetSlot(props) {
  const { widget, editing, style, onDragStart, onDragEnd, onStep, onRemove, children } = props;
  const { id, title } = widget;
  const drag = editing && {
    draggable: true,
    onDragStart: (event) => {
      event.dataTransfer.setData('text/plain', id);
      event.dataTransfer.effectAllowed = 'move';
      onDragStart(event.clientX);
    },
    onDragEnd,
  };
  return (
    <div
      className={`home-slot${editing ? ' editing' : ''}`}
      style={style}
      data-widget={id}
      {...drag}
    >
      <div className="home-slot-body" inert={editing}>
        {children}
      </div>
      {editing && (
        <>
          <button
            type="button"
            className="slot-button slot-remove"
            aria-label={`Remove ${title}`}
            onClick={onRemove}
          >
            <Icon name="x-lg" />
          </button>
          <button
            type="button"
            className="slot-button slot-grip"
            aria-label={`Move ${title} with the arrow keys`}
            onKeyDown={(event) => {
              if (!ARROWS.includes(event.key)) return;
              event.preventDefault();
              onStep(event.key);
            }}
          >
            <Icon name="arrows-move" />
          </button>
        </>
      )}
    </div>
  );
}
