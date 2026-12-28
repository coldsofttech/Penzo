import { greetingFor } from './greetingFor.js';
import Scene from './Scene.jsx';
import { useNow } from './useNow.js';

export default function GreetingBanner({ name, born, type, children }) {
  const { timeZone } = Intl.DateTimeFormat().resolvedOptions();
  const who = { name, born, type, timeZone };
  const { time, season, festive, art, title, line } = greetingFor(useNow(), who);
  const drawing = art ? ` greeting-art greeting-art-${art}` : '';
  return (
    <header className={`greeting greeting-${time} greeting-${season}${drawing}`}>
      <div className="greeting-text">
        <h1>{title}</h1>
        <p className="muted">{children}</p>
        <p className="greeting-line">{line}</p>
      </div>
      {art !== 'birthday' && (
        <Scene time={time} season={season} festive={festive} skyOnly={art !== null} />
      )}
    </header>
  );
}
