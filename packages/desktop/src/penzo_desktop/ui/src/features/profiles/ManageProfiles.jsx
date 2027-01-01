import { useState } from 'react';
import {
  archiveProfile,
  createProfile,
  removeProfile,
  resetPassword,
  unarchiveProfile,
  updateProfile,
} from '../../api/profiles/index.js';
import { countProfileAccounts } from '../../api/accounts/index.js';
import { useListState } from '../../hooks/useListState.js';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { PROFILE_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import ProfileDialogs from './ProfileDialogs.jsx';
import ProfilePanel from './ProfilePanel.jsx';
import { NO_FILTERS } from './filters.js';
import ProfileList from './ProfileList.jsx';
import ProfilesHeader from './ProfilesHeader.jsx';
import RemoveProfile from './RemoveProfile.jsx';
import { AddButton } from '../../shared/components/AddButton/AddButton.jsx';

/** The admin's list of every profile. `children` are shown under the page's header. */
export default function ManageProfiles(props) {
  const { data, change, load, taxRegion, adminId, view = 'rows', pageSize = 10, children } = props;
  // Held here so it outlasts a visit to the form.
  const list = useListState(NO_FILTERS, pageSize);
  // null: the list. Otherwise { mode: 'add' | 'view' | 'edit', profile }.
  const [task, setTask] = useState(null);
  const [issued, setIssued] = useState(null);
  // Set while asking what happens to the accounts of a profile being removed.
  const [leaving, setLeaving] = useState(null);
  // The question being asked:{ kind: 'archive' | 'remove' | 'reset', profile }.
  const [asking, setAsking] = useState(null);

  const count = data.profiles.length;
  const page = (content, action) => (
    <>
      <ProfilesHeader
        summary={`${count === 1 ? '1 profile' : `${count} profiles`} · Shared with your family`}
      >
        {action}
      </ProfilesHeader>
      {children}
      {content}
    </>
  );

  const full = !data.room.adult && !data.room.junior;

  const close = () => setTask(null);
  if (task?.mode === 'add' && full) {
    return page(
      <UpgradePrompt title={PROFILE_LIMIT.title} onClose={close}>
        {PROFILE_LIMIT.text}
      </UpgradePrompt>,
    );
  }

  const save = async (details) => {
    if (task.profile) {
      await updateProfile(task.profile.id, details);
    } else {
      const added = await createProfile(details);
      setIssued({ name: added.name, password: added.temporary_password });
    }
    await load();
    close();
  };

  const reset = (profile) =>
    change(async () => {
      const answer = await resetPassword(profile.id);
      setIssued({ name: profile.name, password: answer.temporary_password });
    });

  const restore = (profile) =>
    change(async () => {
      const answer = await unarchiveProfile(profile.id);
      setIssued({ name: profile.name, password: answer.temporary_password });
    });

  const remove = (profile) =>
    change(async () => {
      const { accounts: count } = await countProfileAccounts(profile.id);
      if (count) setLeaving({ profile, count });
      else await removeProfile(profile.id);
    });

  const others = data.profiles.filter((p) => p.id !== leaving?.profile.id && !p.archived_at);
  const dialogs = (
    <>
      {leaving && (
        <RemoveProfile
          {...leaving}
          others={others}
          adminId={adminId}
          onCancel={() => setLeaving(null)}
          onRemove={(accounts) => {
            setLeaving(null);
            change(() => removeProfile(leaving.profile.id, accounts));
          }}
        />
      )}
      <ProfileDialogs
        asking={asking}
        issued={issued}
        room={data.room}
        onDone={() => setIssued(null)}
        onReset={(profile) => {
          setAsking(null);
          reset(profile);
        }}
        onCancel={() => setAsking(null)}
        onArchive={(profile) => {
          setAsking(null);
          close();
          if (profile.archived_at) restore(profile);
          else change(() => archiveProfile(profile.id));
        }}
        onRemove={(profile) => {
          setAsking(null);
          close();
          remove(profile);
        }}
      />
    </>
  );
  const actionsFor = (profile) => {
    const ask = (kind) => () => setAsking({ kind, profile });
    return {
      onView: () => setTask({ mode: 'view', profile }),
      onEdit: () => setTask({ mode: 'edit', profile }),
      onReset: ask('reset'),
      onArchive: ask('archive'),
      onRestore: ask('archive'),
      onRemove: ask('remove'),
    };
  };

  if (task) {
    return page(
      <>
        <ProfilePanel
          task={task}
          isAdmin={task.profile?.id === adminId}
          on={{ ...actionsFor(task.profile), onCancel: close }}
          avatars={data.avatars}
          profiles={data.profiles}
          room={data.room}
          taxRegion={taxRegion}
          onSave={save}
        />
        {dialogs}
      </>,
    );
  }

  const add = (
    <AddButton pro={full} onClick={() => setTask({ mode: 'add' })}>
      Add a profile
    </AddButton>
  );

  return page(
    <>
      <ProfileList
        profiles={data.profiles}
        adminId={adminId}
        view={view}
        actionsFor={actionsFor}
        state={list}
      />
      {dialogs}
    </>,
    add,
  );
}
