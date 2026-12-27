import { convertToAdult } from '../../api/profiles/index.js';
import SecurityNotice from '../../shared/components/SecurityNotice/SecurityNotice.jsx';
import AdulthoodOffer from './AdulthoodOffer.jsx';
import ManageProfiles from './ManageProfiles.jsx';
import MyProfile from './MyProfile.jsx';
import { useProfiles } from './useProfiles.js';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';

/** The admin manages every profile; a member sees only their own. */
export default function ProfilesScreen({ session }) {
  const { data, change, load, error } = useProfiles();

  if (!data) return error ? <p role="alert">{error}</p> : <Skeleton layout="rows" />;

  const own = data.profiles.find((profile) => profile.id === session.profile_id);
  return (
    <>
      {error && <p role="alert">{error}</p>}
      {session.is_admin ? (
        <>
          <AdulthoodOffer due={data.due} onConvert={(id) => change(() => convertToAdult(id))} />
          <ManageProfiles
            data={data}
            change={change}
            load={load}
            taxRegion={session.tax_region}
            adminId={session.profile_id}
          />
        </>
      ) : (
        own && <MyProfile profile={own} avatars={data.avatars} load={load} />
      )}
      <SecurityNotice />
    </>
  );
}
