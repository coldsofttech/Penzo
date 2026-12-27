import { useEffect, useState } from 'react';
import { listAvatars, listProfiles, updateProfile } from '../../api/profiles/index.js';
import { useAction } from '../../hooks/useAction.js';
import AvatarChoice from '../../shared/components/Avatar/AvatarChoice.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';

/** The signed-in profile's own avatar. */
export default function AvatarSettings({ profileId }) {
  const [avatars, setAvatars] = useState(null);
  const [avatar, setAvatar] = useState('');
  const [saved, setSaved] = useState(false);
  const { run, error } = useAction();
  const action = useAction();

  useEffect(() => {
    run(async () => {
      const [profiles, choices] = await Promise.all([listProfiles(), listAvatars()]);
      setAvatar(profiles.find((profile) => profile.id === profileId)?.avatar ?? '');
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
        <AvatarChoice avatars={avatars} value={avatar} onChange={choose} />
      </Form>
      {saved && <p role="status">Avatar saved.</p>}
    </>
  );
}
