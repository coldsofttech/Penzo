import { convertToAdult } from '../../api/profiles/index.js';
import AdulthoodOffer from './AdulthoodOffer.jsx';
import ManageProfiles from './ManageProfiles.jsx';
import ProfilesHeader from './ProfilesHeader.jsx';
import MyProfile from './MyProfile.jsx';
import { useProfiles } from './useProfiles.js';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';

/** The admin manages every profile. With `mine`, or for a member, only their own is shown. */
export default function ProfilesScreen({ session, view = 'rows', pageSize = 10, mine }) {
  const { data, change, load, error, clearError } = useProfiles();

  if (!data) return error ? <p role="alert">{error}</p> : <Skeleton layout={view} />;

  const own = data.profiles.find((profile) => profile.id === session.profile_id);
  const banner = <ErrorBanner message={error} onClose={clearError} />;
  return (
    <>
      {session.is_admin && !mine ? (
        <ManageProfiles
          data={data}
          change={change}
          load={load}
          taxRegion={session.tax_region}
          adminId={session.profile_id}
          view={view}
          pageSize={pageSize}
        >
          {banner}
          <AdulthoodOffer due={data.due} onConvert={(id) => change(() => convertToAdult(id))} />
        </ManageProfiles>
      ) : (
        own && (
          <>
            <ProfilesHeader title="My profile" summary="Your name, picture, details and password" />
            {banner}
            <div className="my-profile">
              <MyProfile
                profile={own}
                profiles={data.profiles}
                avatars={data.avatars}
                load={load}
                admin={session.is_admin}
              />
            </div>
          </>
        )
      )}
    </>
  );
}
