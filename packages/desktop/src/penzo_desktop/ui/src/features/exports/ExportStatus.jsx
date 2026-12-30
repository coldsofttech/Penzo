import Icon from '../../shared/components/Icon/Icon.jsx';

/** Says an export is being prepared. How it ended arrives as a notification. */
export default function ExportStatus({ job }) {
  if (!job) return null;
  return (
    <div className="toast-area" role="status">
      <div className="toast">
        <header>
          <span className="account-icon">
            <Icon name="hourglass-split" />
          </span>
          <span className="toast-kind">Export</span>
        </header>
        <strong>Preparing export…</strong>
        <p>{job.file_name || 'You can carry on using Penzo.'}</p>
      </div>
    </div>
  );
}
