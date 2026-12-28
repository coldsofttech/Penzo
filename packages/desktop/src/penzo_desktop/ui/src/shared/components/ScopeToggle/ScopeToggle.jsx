import SegmentedToggle from '../SegmentedToggle/SegmentedToggle.jsx';

const SCOPES = [
  ['own', 'Own'],
  ['all', 'All profiles'],
];

/** Switches the admin's list between their own and every profile's. */
export default function ScopeToggle({ scope, onScope, label = 'Whose accounts' }) {
  return <SegmentedToggle label={label} options={SCOPES} value={scope} onChange={onScope} />;
}
