import Choice from '../Choice.jsx';
import WidgetSettings from '../WidgetSettings.jsx';

/** What the notifications widget can be set to. */
export default function NotificationsSettings({ settings, onChange, onClose }) {
  return (
    <WidgetSettings name="Notifications" {...{ settings, onChange, onClose }}>
      {(draft, set) => (
        <Choice
          label="How many"
          options={[
            [5, 'Top 5'],
            [10, 'Top 10'],
          ]}
          value={draft.count}
          onChange={set('count')}
        />
      )}
    </WidgetSettings>
  );
}
