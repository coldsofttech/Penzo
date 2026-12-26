import { useState } from 'react';
import { convertToAdult } from '../../api/profiles.js';
import SecurityNotice from '../../shared/components/SecurityNotice.jsx';
import AdulthoodOffer from './AdulthoodOffer.jsx';
import ManageProfiles from './ManageProfiles.jsx';
import ProfilePicker from './ProfilePicker.jsx';
import { useProfiles } from './useProfiles.js';

export default function ProfilesScreen({ taxRegion, onChoose }) {
  const { data, change, load, error } = useProfiles();
  const [managing, setManaging] = useState(false);

  if (!data) return error ? <p role="alert">{error}</p> : <p>Loading…</p>;

  const active = data.profiles.filter((profile) => !profile.archived_at);
  return (
    <>
      {error && <p role="alert">{error}</p>}
      {managing ? (
        <ManageProfiles
          data={data}
          change={change}
          load={load}
          taxRegion={taxRegion}
          onDone={() => setManaging(false)}
        />
      ) : (
        <>
          <h2>Who is using Penzo?</h2>
          <AdulthoodOffer due={data.due} onConvert={(id) => change(() => convertToAdult(id))} />
          <ProfilePicker profiles={active} onChoose={onChoose} />
          <button type="button" onClick={() => setManaging(true)}>
            {active.length ? 'Manage profiles' : 'Add the first profile'}
          </button>
        </>
      )}
      <SecurityNotice />
    </>
  );
}
