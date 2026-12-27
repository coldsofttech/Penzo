/** A row of buttons that picks which part of a page shows: `tabs` holds `[id, label]`. */
export default function Tabs({ tabs, tab, onTab }) {
  return (
    <div className="tabs" role="group" aria-label="Show">
      {tabs.map(([id, label]) => (
        <button key={id} type="button" aria-pressed={tab === id} onClick={() => onTab(id)}>
          {label}
        </button>
      ))}
    </div>
  );
}
