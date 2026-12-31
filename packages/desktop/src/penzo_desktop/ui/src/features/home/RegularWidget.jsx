import { useContext, useState } from 'react';
import RegularSlot from '../../shared/components/RegularSlot/RegularSlot.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { HomeContext } from './HomeContext.js';
import SizeSettings from './SizeSettings.jsx';
import Widget from './Widget.jsx';

/** Pro: regular payments coming up, or changed in amount. The add-on draws the list. */
export default function RegularWidget({ slot, title, icon, settings, onChange }) {
  const { onOpen } = useContext(HomeContext);
  const [editing, setEditing] = useState(false);
  const [open] = useState(() => () => onOpen('regular-payments'));
  return (
    <Widget
      {...{ icon, title }}
      className={`sized-list size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      <RegularSlot slot={slot} onOpen={open} fallback={<Skeleton />} />
      {editing && (
        <SizeSettings {...{ title, settings, onChange }} onClose={() => setEditing(false)} />
      )}
    </Widget>
  );
}
