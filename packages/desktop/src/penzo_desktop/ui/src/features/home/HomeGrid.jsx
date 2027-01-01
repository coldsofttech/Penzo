import { useRef, useState } from 'react';
import { arrange, COLUMNS, dropped, GAP, stepped } from './arrange.js';
import HomeWidget from './HomeWidget.jsx';
import { useHeights } from './useHeights.js';
import { settingsFor } from './widgets.js';
import WidgetSlot from './WidgetSlot.jsx';

const area = ({ column, columns, rows, top, height }) => ({
  gridColumn: `${column + 1} / span ${columns}`,
  gridRow: `${Math.round(top) + 1} / span ${Math.round(height) + GAP}`,
  // A widget is no taller than the rows of its size.
  '--rows': rows,
});

/** The widgets where the profile put them; while editing they can be dragged anywhere. */
export default function HomeGrid({ saved, editing, period, admin, onChange, onLayout }) {
  const grid = useRef(null);
  const drag = useRef(null);
  const [target, setTarget] = useState(null);
  const names = arrange(saved)
    .map((item) => item.id)
    .sort()
    .join();
  const items = arrange(saved, useHeights(grid, names));

  const columnAt = (x) => {
    const box = grid.current.getBoundingClientRect();
    return Math.floor(((x - box.left) / box.width) * COLUMNS);
  };
  // The layout if the widget being dragged were let go here.
  const landing = (event) => {
    const { id, grabbed } = drag.current;
    const y = event.clientY - grid.current.getBoundingClientRect().top;
    return dropped(saved, items, id, columnAt(event.clientX) - grabbed, y);
  };
  const finish = () => {
    drag.current = null;
    setTarget(null);
  };
  const ghost = target && arrange(target.layout, target.heights).find((i) => i.id === target.id);

  return (
    <div className="home-board">
      <div
        ref={grid}
        className="grid home-grid"
        onDragOver={(event) => {
          if (!drag.current) return;
          event.preventDefault();
          const heights = Object.fromEntries(items.map((item) => [item.id, item.height]));
          setTarget({ id: drag.current.id, layout: landing(event), heights });
        }}
        onDrop={(event) => {
          if (!drag.current) return;
          event.preventDefault();
          onLayout(landing(event));
          finish();
        }}
      >
        {items.map((widget) => (
          <WidgetSlot
            key={widget.id}
            {...{ widget, editing }}
            style={area(widget)}
            onDragStart={(x) => {
              drag.current = { id: widget.id, grabbed: columnAt(x) - widget.column };
            }}
            onDragEnd={finish}
            onStep={(key) => onLayout(stepped(saved, items, widget.id, key))}
            onRemove={() => onChange(widget.id, { hidden: true })}
          >
            <HomeWidget
              {...{ widget, period, admin }}
              settings={settingsFor(saved, widget.id)}
              onChange={(changes) => onChange(widget.id, changes)}
            />
          </WidgetSlot>
        ))}
        {ghost && <div className="drop-ghost" style={area(ghost)} />}
      </div>
    </div>
  );
}
