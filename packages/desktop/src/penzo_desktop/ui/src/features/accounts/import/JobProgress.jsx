/** How far a read or save has got, with a way to stop it. */
export default function JobProgress({ job, onCancel }) {
  const { label, done, total } = job;
  return (
    <div className="import-job">
      <span role="status">{label}…</span>
      {/* Without a total the bar just moves. */}
      <progress aria-label={label} value={total ? done : undefined} max={total || undefined} />
      {total > 0 && (
        <span>
          {done} of {total}
        </span>
      )}
      <button type="button" onClick={onCancel}>
        Cancel
      </button>
    </div>
  );
}
