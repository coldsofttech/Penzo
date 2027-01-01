import RailButton from '../Rail/RailButton.jsx';

export default function ThemeToggle({ theme, onToggle, expanded }) {
  const next = theme === 'light' ? 'dark' : 'light';
  return (
    <RailButton
      label={`Switch to ${next} theme`}
      text={`${next === 'dark' ? 'Dark' : 'Light'} theme`}
      icon={theme === 'light' ? 'moon' : 'sun'}
      expanded={expanded}
      onClick={onToggle}
    />
  );
}
