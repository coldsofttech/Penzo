/** The buttons under a step: the way back on the left, the way forward on the right. */
export default function StepActions({ children }) {
  return (
    <div className="import-actions">
      <p className="form-actions">{children}</p>
    </div>
  );
}
