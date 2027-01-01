import BackPill from '../../shared/components/BackPill/BackPill.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';

/** The top of the list of banks and companies, or of the names waiting to join it. */
export default function InstitutionsHeader(props) {
  const { formats, formatCount, reviewing, admin, institutions, limit, waiting, onTab, children } =
    props;
  const back = <BackPill label="All banks & companies" onClick={() => onTab('all')} />;
  if (formats) {
    const count = formatCount === 1 ? '1 format' : `${formatCount} formats`;
    return (
      <PageHeader
        icon="file-earmark-spreadsheet"
        title="Banks & companies - Statement formats"
        summary={`${formatCount === null ? '' : `${count} · `}Saved column choices for statement imports`}
      >
        {back}
      </PageHeader>
    );
  }
  if (reviewing) {
    return (
      <PageHeader
        icon="hourglass-split"
        title="Banks & companies - Pending approval"
        summary={waiting === 1 ? '1 name to review' : `${waiting} names to review`}
      >
        {back}
      </PageHeader>
    );
  }
  const added = institutions?.filter((institution) => institution.custom).length;
  const used = limit === null ? added : `${added} of ${limit}`;
  const counts = institutions
    ? `${institutions.length} listed · ${used} added by ${admin ? 'you' : 'your admin'} · `
    : '';
  return (
    <PageHeader icon="bank" title="Banks & companies" summary={`${counts}Shared with your family`}>
      <div className="header-actions">
        {waiting > 0 && (
          <button type="button" className="approvals-pill" onClick={() => onTab('pending')}>
            <span className="approvals-count">{waiting}</span>
            {waiting === 1 ? 'approval pending' : 'approvals pending'}
            <Icon name="chevron-right" />
          </button>
        )}
        {admin && (
          <button type="button" onClick={() => onTab('formats')}>
            <Icon name="file-earmark-spreadsheet" /> Statement formats
          </button>
        )}
        {children}
      </div>
    </PageHeader>
  );
}
