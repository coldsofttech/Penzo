import SegmentedToggle from '../../shared/components/SegmentedToggle/SegmentedToggle.jsx';

const SCOPES = [
  ['own', 'Own'],
  ['all', 'All profiles'],
];

/** Switches the admin's list between their own accounts and every profile's. */
export default function ScopeToggle({ scope, onScope }) {
  return (
    <SegmentedToggle label="Whose accounts" options={SCOPES} value={scope} onChange={onScope} />
  );
}
