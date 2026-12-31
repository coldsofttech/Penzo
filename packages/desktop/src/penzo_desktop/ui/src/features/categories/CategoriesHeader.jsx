import BackPill from '../../shared/components/BackPill/BackPill.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import { AddButton } from '../../shared/components/AddButton/AddButton.jsx';

/** The top of the list of categories, or of what is waiting to join it. */
export default function CategoriesHeader(props) {
  const { reviewing, categories, waiting, full, rulesLocked, onReview, onBack, onAdd, onRules } =
    props;
  if (reviewing) {
    return (
      <PageHeader
        icon="hourglass-split"
        title="Categories - Pending approval"
        summary={waiting === 1 ? '1 entry to review' : `${waiting} entries to review`}
      >
        <BackPill label="All categories" onClick={onBack} />
      </PageHeader>
    );
  }
  const subs = categories?.filter((each) => each.parent_id).length;
  const counts = categories
    ? `${categories.length - subs} categories · ${subs} subcategories · `
    : '';
  return (
    <PageHeader icon="tags" title="Categories" summary={`${counts}What your money is spent on`}>
      {categories && (
        <div className="header-actions">
          {waiting > 0 && (
            <button type="button" className="approvals-pill" onClick={onReview}>
              <span className="approvals-count">{waiting}</span>
              {waiting === 1 ? 'approval pending' : 'approvals pending'}
              <Icon name="chevron-right" />
            </button>
          )}
          <button type="button" onClick={onRules}>
            <Icon name="funnel" /> Rules
            {rulesLocked && <ProBadge />}
          </button>
          <AddButton pro={full} onClick={onAdd}>
            Add a category
          </AddButton>
        </div>
      )}
    </PageHeader>
  );
}
