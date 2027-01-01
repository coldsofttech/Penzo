import { percent } from './slices.js';

// A circle this size has a circumference of 100, so a share is its own dash length.
const RADIUS = 100 / (2 * Math.PI);
const GAP = 0.5;
const ring = { cx: 20, cy: 20, r: RADIUS };

// What makes a slice of a chart shown alone something to focus, read and choose.
function reachable(slice, money, onActive, onCategory) {
  const opens = Boolean(slice.id && onCategory);
  const spoken = `${slice.name}, ${money(slice.minor)}, ${percent(slice.share)}`;
  return {
    role: opens ? 'button' : 'img',
    tabIndex: 0,
    'aria-label': opens ? `${spoken}: show subcategories` : spoken,
    onFocus: () => onActive(slice.name),
    onBlur: () => onActive(''),
    ...(opens && {
      onClick: () => onCategory(slice.id),
      onKeyDown: (event) => {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        onCategory(slice.id);
      },
    }),
  };
}

/**
 * A ring of slices. The middle shows the total, or the slice being pointed at. With `alone`,
 * there being no list beside it, each slice can be focused, and opened with `onCategory`.
 */
export default function Donut(props) {
  const { slices, total, money, active, onActive, alone, onCategory } = props;
  const chosen = slices.find((slice) => slice.name === active);
  return (
    <div className="donut">
      <svg
        viewBox="0 0 40 40"
        {...(alone ? { role: 'group', 'aria-label': 'Spending chart' } : { 'aria-hidden': true })}
      >
        <circle className="track" {...ring} />
        {slices
          .filter((slice) => slice.share > 0)
          .map((slice) => {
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
                {...(alone && reachable(slice, money, onActive, onCategory))}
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
