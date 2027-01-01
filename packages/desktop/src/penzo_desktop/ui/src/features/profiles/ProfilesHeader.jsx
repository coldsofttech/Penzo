import PageHeader from '../../shared/components/PageHeader/PageHeader.jsx';

/** The top of the Profiles page, for the admin and for a member. */
export default function ProfilesHeader({ title = 'Profiles', summary, children }) {
  return (
    <PageHeader icon="people" title={title} summary={summary}>
      {children && <div className="header-actions">{children}</div>}
    </PageHeader>
  );
}
