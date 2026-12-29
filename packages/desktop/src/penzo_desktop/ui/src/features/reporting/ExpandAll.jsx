import Icon from '../../shared/components/Icon/Icon.jsx';

/** Opens every category, or closes them all once they are open. */
export default function ExpandAll({ allOpen, onToggle }) {
  return (
    <button type="button" className="report-all" onClick={onToggle}>
      <Icon name={allOpen ? 'chevron-contract' : 'chevron-expand'} />
      {allOpen ? 'Collapse all' : 'Expand all'}
    </button>
  );
}
