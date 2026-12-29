/** The cell that ticks one pending entry. */
export default function Tick({ name, checked, onChange }) {
  return (
    <td className="pending-tick">
      <input type="checkbox" aria-label={`Select ${name}`} checked={checked} onChange={onChange} />
    </td>
  );
}
