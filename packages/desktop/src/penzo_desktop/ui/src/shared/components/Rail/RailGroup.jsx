/** Related pages of the menu. The heading shows only when the menu is expanded. */
export default function RailGroup({ label, expanded, children }) {
  return (
    <div className="rail-group" role="group" aria-label={label}>
      {expanded && (
        <span className="rail-heading" aria-hidden="true">
          {label}
        </span>
      )}
      {children}
    </div>
  );
}
