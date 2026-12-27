import Icon from '../../shared/components/Icon/Icon.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';

/** The top of the list of merchants, or of what is waiting to join it. */
export default function MerchantsHeader(props) {
  const { reviewing, merchants, waiting, full, onReview, onBack, onAdd } = props;
  if (reviewing) {
    return (
      <PageHeader
        icon="hourglass-split"
        title="Merchants - Pending approval"
        summary={waiting === 1 ? '1 entry to review' : `${waiting} entries to review`}
      >
        <div className="header-actions">
          <button type="button" className="approvals-pill" onClick={onBack}>
            <Icon name="chevron-left" /> All merchants
          </button>
        </div>
      </PageHeader>
    );
  }
  const count = merchants ? `${merchants.length} merchants · ` : '';
  return (
    <PageHeader icon="shop" title="Merchants" summary={`${count}Who your money is paid to`}>
      {merchants && (
        <div className="header-actions">
          {waiting > 0 && (
            <button type="button" className="approvals-pill" onClick={onReview}>
              <span className="approvals-count">{waiting}</span>
              {waiting === 1 ? 'approval pending' : 'approvals pending'}
              <Icon name="chevron-right" />
            </button>
          )}
          <button type="button" className="button-primary" onClick={onAdd}>
            <Icon name="plus-lg" /> Add a merchant
            {full && <ProBadge />}
          </button>
        </div>
      )}
    </PageHeader>
  );
}
