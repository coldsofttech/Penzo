const WIDTH = 100;
const HEIGHT = 24;

const time = ({ date }) => Date.parse(date);

/** How one balance moved: the change since the start, and a small line. */
export default function TrendLine({ name, points, money }) {
  const change = points.at(-1).balance_minor - points[0].balance_minor;
  const sign = change > 0 ? '+' : '−';
  const text = change === 0 ? 'No change' : `${sign}${money(Math.abs(change))}`;
  const values = points.map((point) => point.balance_minor);
  const low = Math.min(...values);
  const range = Math.max(...values) - low;
  const span = time(points.at(-1)) - time(points[0]);
  const x = (point) => (span ? ((time(point) - time(points[0])) / span) * WIDTH : 0);
  // A balance that never moved is a line across the middle.
  const y = (value) => (range ? HEIGHT - 1 - ((value - low) / range) * (HEIGHT - 2) : HEIGHT / 2);
  return (
    <span className="account-trend">
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        preserveAspectRatio="none"
        role="img"
        aria-label={`${name} balance over the period`}
      >
        {points.length > 1 && (
          <polyline
            points={points.map((point) => `${x(point)},${y(point.balance_minor)}`).join(' ')}
          />
        )}
      </svg>
      <small className="muted">{text}</small>
    </span>
  );
}
