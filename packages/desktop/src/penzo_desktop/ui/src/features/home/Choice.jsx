import SegmentedToggle from '../../shared/components/SegmentedToggle/SegmentedToggle.jsx';

/** A labelled pair of buttons in a widget's settings. */
export default function Choice({ label, ...toggle }) {
  return (
    <div className="setting">
      <span aria-hidden="true">{label}</span>
      <SegmentedToggle label={label} {...toggle} />
    </div>
  );
}
