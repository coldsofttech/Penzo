import { useEffect, useState } from 'react';
import { listAvatars, listProfiles, updateProfile } from '../../api/profiles/index.js';
import { useAction } from '../../hooks/useAction.js';
import { usedAvatars } from '../../shared/components/Avatar/usedAvatars.js';
import AvatarChoice from '../../shared/components/Avatar/AvatarChoice.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';

/** The signed-in profile's own avatar. */
export default function AvatarSettings({ profileId }) {
  const [avatars, setAvatars] = useState(null);
  const [avatar, setAvatar] = useState('');
  const [saved, setSaved] = useState(false);
  const [used, setUsed] = useState(null);
  const { run, error } = useAction();
  const action = useAction();

  useEffect(() => {
    run(async () => {
      const [profiles, choices] = await Promise.all([listProfiles(), listAvatars()]);
      setAvatar(profiles.find((profile) => profile.id === profileId)?.avatar ?? '');
      setUsed(usedAvatars(profiles, profileId));
      setAvatars(choices);
    });
  }, [profileId, run]);

  if (!avatars) return error ? <p role="alert">{error}</p> : <Skeleton layout="rows" count={1} />;

  const choose = (value) => {
    setSaved(false);
    setAvatar(value);
  };

  const save = async () => {
    setSaved(false);
    await updateProfile(profileId, { avatar });
    setSaved(true);
  };

  return (
    <>
      <Form title="Your avatar" action={action} submitLabel="Save avatar" onSubmit={save}>
        <AvatarChoice avatars={avatars} value={avatar} used={used} onChange={choose} />
      </Form>
      <SuccessBanner message={saved && 'Avatar saved.'} onClose={() => setSaved(false)} />
    </>
  );
}
