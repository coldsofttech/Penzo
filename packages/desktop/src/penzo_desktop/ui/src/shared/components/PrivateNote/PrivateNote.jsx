/** Says that only the profile that added something can use it so far. */
export default function PrivateNote({ item }) {
  return item.shared === false ? <small className="muted">(only you, until approved)</small> : null;
}
