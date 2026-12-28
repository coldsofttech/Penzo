import { percent } from './slices.js';

// A circle this size has a circumference of 100, so a share is its own dash length.
const RADIUS = 100 / (2 * Math.PI);
const GAP = 0.5;
const ring = { cx: 20, cy: 20, r: RADIUS };

/** A ring of slices. The middle shows the total, or the slice being pointed at. */
export default function Donut({ slices, total, money, active, onActive }) {
  const chosen = slices.find((slice) => slice.name === active);
  return (
    <div className="donut">
      <svg viewBox="0 0 40 40" aria-hidden="true">
        <circle className="track" {...ring} />
        {slices.map((slice) => {
          const drawn = Math.max(slice.share - (slices.length > 1 ? GAP : 0), 0.2);
          return (
            <circle
              key={slice.name}
              className={`slice tone-${slice.tone}${chosen && chosen !== slice ? ' dim' : ''}${
                chosen === slice ? ' lift' : ''
              }`}
              {...ring}
              // The dash and its gap must add up to the circle, or the slice cannot wrap round.
              strokeDasharray={`${drawn} ${100 - drawn}`}
              strokeDashoffset={25 - slice.before}
              onPointerEnter={() => onActive(slice.name)}
              onPointerLeave={() => onActive('')}
            />
          );
        })}
      </svg>
      <p>
        <small className="muted">{chosen ? chosen.name : 'Total spent'}</small>
        <strong>{money(chosen ? chosen.minor : total)}</strong>
        {chosen && <small className="muted">{percent(chosen.share)}</small>}
      </p>
    </div>
  );
}
