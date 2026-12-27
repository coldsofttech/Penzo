/** Says that only the profile that added a category can use it so far. */
export default function PrivateNote({ category }) {
  return category.shared ? null : <small className="muted">(only you, until approved)</small>;
}
