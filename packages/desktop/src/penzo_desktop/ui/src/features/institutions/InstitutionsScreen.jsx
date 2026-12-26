import { useState } from 'react';
import {
  createInstitution,
  deleteInstitution,
  splitInstitution,
  updateInstitution,
} from '../../api/institutions/index.js';
import EmptyState from '../../shared/components/EmptyState/EmptyState.jsx';
import DeleteInstitution from './DeleteInstitution.jsx';
import InstitutionForm from './InstitutionForm.jsx';
import InstitutionRow from './InstitutionRow.jsx';
import SplitInstitution from './SplitInstitution.jsx';
import { useInstitutions } from './useInstitutions.js';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';

/** The admin's own institutions, for those missing from the shipped list. */
export default function InstitutionsScreen() {
  const { institutions, countries, change, load, error } = useInstitutions();
  // null: the list. Otherwise { mode: 'add' | 'edit' | 'split' | 'delete', institution }.
  const [task, setTask] = useState(null);

  if (!institutions) return error ? <p role="alert">{error}</p> : <Skeleton layout="rows" />;

  const custom = institutions.filter((institution) => institution.custom);
  const done = async (work) => {
    await work();
    await load();
    setTask(null);
  };

  const deleting = task?.mode === 'delete';
  if (task && !deleting) {
    const { mode, institution } = task;
    return (
      <>
        {mode === 'split' ? (
          <SplitInstitution
            institution={institution}
            institutions={institutions}
            onSplit={(choice) => done(() => splitInstitution(institution.id, choice))}
          />
        ) : (
          <InstitutionForm
            institution={institution}
            countries={countries}
            onSave={(details) =>
              done(() =>
                institution
                  ? updateInstitution(institution.id, details)
                  : createInstitution(details),
              )
            }
          />
        )}
        <button type="button" onClick={() => setTask(null)}>
          Cancel
        </button>
      </>
    );
  }

  return (
    <>
      {error && <p role="alert">{error}</p>}
      {deleting && (
        <DeleteInstitution
          institution={task.institution}
          onCancel={() => setTask(null)}
          onDelete={() => {
            setTask(null);
            change(() => deleteInstitution(task.institution.id));
          }}
        />
      )}
      {custom.length ? (
        <ul className="profile-list">
          {custom.map((institution) => (
            <InstitutionRow
              key={institution.id}
              institution={institution}
              onEdit={() => setTask({ mode: 'edit', institution })}
              onSplit={() => setTask({ mode: 'split', institution })}
              onDelete={() => setTask({ mode: 'delete', institution })}
            />
          ))}
        </ul>
      ) : (
        <EmptyState icon="bank">No banks or companies of your own yet.</EmptyState>
      )}
      <button type="button" onClick={() => setTask({ mode: 'add' })}>
        Add a bank or company
      </button>
      <p className="muted">
        Well known banks and companies are already included. Add one only if it is missing.
      </p>
    </>
  );
}
