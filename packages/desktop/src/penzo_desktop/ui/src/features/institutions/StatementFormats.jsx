import { useEffect, useState } from 'react';
import { deleteFormat, listAllFormats, renameFormat } from '../../api/importers/index.js';
import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import NoMatches from '../../shared/components/NoMatches/NoMatches.jsx';
import { useAction } from '../../hooks/useAction.js';
import { filterFormats, NO_FORMAT_FILTERS } from './formatFilters.js';
import StatementFormatFilters from './StatementFormatFilters.jsx';
import StatementFormatsTable from './StatementFormatsTable.jsx';

/** Every saved statement format, for the admin to rename or delete. */
export default function StatementFormats({ onCount }) {
  const [formats, setFormats] = useState(null);
  const [filters, setFilters] = useState(NO_FORMAT_FILTERS);
  // null, or { format, name } while renaming; name is absent while deleting.
  const [task, setTask] = useState(null);
  const { run, error } = useAction();

  useEffect(() => {
    run(async () => setFormats(await listAllFormats()));
  }, [run]);

  const apply = (change) =>
    run(async () => {
      await change();
      setTask(null);
      setFormats(await listAllFormats());
    });

  useEffect(() => {
    if (formats) onCount?.(formats.length);
  }, [formats, onCount]);

  if (!formats) return error ? <p role="alert">{error}</p> : null;
  if (!formats.length) {
    return (
      <div className="card accounts-empty">
        <EmptyState icon="file-earmark-spreadsheet">No formats yet</EmptyState>
        <p className="muted">
          Import a statement from the Accounts screen and save its column choices as a format.
        </p>
      </div>
    );
  }
  const shown = filterFormats(formats, filters);
  return (
    <>
      {error && <p role="alert">{error}</p>}
      <div className="accounts-toolbar">
        <StatementFormatFilters formats={formats} filters={filters} onChange={setFilters} />
      </div>
      {shown.length ? (
        <StatementFormatsTable
          formats={shown}
          onRename={(format) => setTask({ format, name: format.name })}
          onDelete={(format) => setTask({ format })}
        />
      ) : (
        <NoMatches
          title="No formats match"
          hint="Try another name, or clear the filters."
          clearLabel="Clear filters"
          onClear={() => setFilters(NO_FORMAT_FILTERS)}
        />
      )}
      {task?.name !== undefined && (
        <EditDialog
          title="Rename format"
          icon="pencil"
          submitLabel="Save"
          disabled={!task.name.trim()}
          onSave={() => apply(() => renameFormat(task.format.id, task.name))}
          onCancel={() => setTask(null)}
        >
          <label>
            Name
            <input
              value={task.name}
              maxLength={60}
              onChange={(event) => setTask({ ...task, name: event.target.value })}
            />
          </label>
        </EditDialog>
      )}
      {task && task.name === undefined && (
        <ConfirmDialog
          title={`Delete ${task.format.name}`}
          icon="trash3"
          confirmLabel="Delete"
          phrase={task.format.name}
          onCancel={() => setTask(null)}
          onConfirm={() => apply(() => deleteFormat(task.format.id))}
        >
          <p>Imported transactions are not affected.</p>
        </ConfirmDialog>
      )}
    </>
  );
}
