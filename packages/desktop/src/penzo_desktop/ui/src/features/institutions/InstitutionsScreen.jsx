import { useState } from 'react';
import {
  createInstitution,
  deleteInstitution,
  updateInstitution,
} from '../../api/institutions/index.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import { useListState } from '../../hooks/useListState.js';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import DeleteInstitution from './DeleteInstitution.jsx';
import InstitutionForm from './InstitutionForm.jsx';
import InstitutionList from './InstitutionList.jsx';
import InstitutionsHeader from './InstitutionsHeader.jsx';
import PendingApproval from './PendingApproval.jsx';
import { NO_FILTERS } from './filters.js';
import { useInstitutions } from './useInstitutions.js';

/**
 * Every institution: the system ones, and those the admin added for what is missing.
 * Every profile can look; only the admin can change anything.
 */
export default function InstitutionsScreen({ session, view = 'rows', pageSize = 10, ...props }) {
  const [tab, setTab] = useState(props.initialTab ?? 'all');
  // Held here so it outlasts a visit to the form.
  const list = useListState(NO_FILTERS, pageSize);
  const { institutions, countries, pending, change, load, error } = useInstitutions(
    session.is_admin,
  );
  const admin = session.is_admin;
  // null: the list. Otherwise { mode: 'add' | 'view' | 'edit', institution }.
  const [task, setTask] = useState(null);
  const [deleting, setDeleting] = useState(null);

  const page = (content, action) => (
    <>
      <InstitutionsHeader
        reviewing={tab === 'pending'}
        admin={admin}
        institutions={institutions}
        waiting={pending.length}
        onTab={(next) => {
          setTask(null);
          setTab(next);
        }}
      >
        {action}
      </InstitutionsHeader>
      {content}
    </>
  );

  if (!institutions) return page(error ? <p role="alert">{error}</p> : <Skeleton layout={view} />);

  const done = async (work) => {
    await work();
    await load();
    setTask(null);
  };
  const cancel = () => setTask(null);
  const dialog = deleting && (
    <DeleteInstitution
      institution={deleting}
      onCancel={() => setDeleting(null)}
      onDelete={() => {
        setDeleting(null);
        setTask(null);
        change(() => deleteInstitution(deleting.id));
      }}
    />
  );

  if (task) {
    const { mode, institution } = task;
    return page(
      <div className="account-panel">
        {error && <p role="alert">{error}</p>}
        <InstitutionForm
          // A new form for each mode, so the Edit button never turns into Save mid-click.
          key={mode}
          viewing={mode === 'view'}
          institution={institution}
          countries={countries}
          onEdit={admin ? () => setTask({ mode: 'edit', institution }) : undefined}
          onDelete={() => setDeleting(institution)}
          onCancel={cancel}
          onSave={(details) =>
            done(() =>
              institution ? updateInstitution(institution.id, details) : createInstitution(details),
            )
          }
        />
        {dialog}
      </div>,
    );
  }

  const add = admin && (
    <button type="button" className="button-primary" onClick={() => setTask({ mode: 'add' })}>
      <Icon name="plus-lg" /> Add a bank or company
    </button>
  );
  const actionsFor = (institution) => ({
    onView: () => setTask({ mode: 'view', institution }),
    // Without these, there is no menu and no Edit button.
    ...(admin && {
      onEdit: () => setTask({ mode: 'edit', institution }),
      onDelete: () => setDeleting(institution),
    }),
  });

  return page(
    <>
      {error && <p role="alert">{error}</p>}
      {tab === 'pending' ? (
        <PendingApproval
          pending={pending}
          institutions={institutions}
          pageSize={pageSize}
          onDone={async (work) => {
            await done(work);
            props.onReviewed?.();
          }}
          onChange={async (work) => {
            await change(work);
            props.onReviewed?.();
          }}
        />
      ) : (
        <InstitutionList
          institutions={institutions}
          view={view}
          actionsFor={actionsFor}
          profile={session.profile_id}
          state={list}
        />
      )}
      {dialog}
    </>,
    tab === 'all' && add,
  );
}
