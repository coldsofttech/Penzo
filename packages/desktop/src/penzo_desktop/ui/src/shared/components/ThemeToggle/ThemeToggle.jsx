import Icon from '../Icon/Icon.jsx';

export default function ThemeToggle({ theme, onToggle }) {
  const label = theme === 'light' ? 'Switch to dark theme' : 'Switch to light theme';
  return (
    <button type="button" className="rail-item" aria-label={label} title={label} onClick={onToggle}>
      <Icon name={theme === 'light' ? 'moon' : 'sun'} />
    </button>
  );
}
