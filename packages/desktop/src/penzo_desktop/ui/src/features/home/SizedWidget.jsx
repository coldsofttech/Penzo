import { useState } from 'react';
import SizeSettings from './SizeSettings.jsx';
import Widget from './Widget.jsx';

/** A widget whose only settings are its size and whether it is on the page. */
export default function SizedWidget({
  icon,
  title,
  subtitle,
  settings,
  onChange,
  footer,
  children,
}) {
  const [editing, setEditing] = useState(false);
  return (
    <Widget
      {...{ icon, title, subtitle, footer }}
      className={`size-${settings.size}`}
      onSettings={() => setEditing(true)}
    >
      {children}
      {editing && (
        <SizeSettings {...{ title, settings, onChange }} onClose={() => setEditing(false)} />
      )}
    </Widget>
  );
}
