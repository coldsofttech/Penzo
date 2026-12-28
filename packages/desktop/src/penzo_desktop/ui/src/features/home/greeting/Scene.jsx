/** Positions for the pieces that fall or float across the sky. */
const SPOTS = [
  [20, 22],
  [52, 54],
  [88, 16],
  [122, 46],
  [208, 58],
  [222, 20],
];
const SHAPES = {
  spring: (
    <path d="M0-4a2 2 0 0 1 0 4a2 2 0 0 1 0 4a2 2 0 0 1 0-4a2 2 0 0 1 0-4ZM-4 0a2 2 0 0 1 4 0a2 2 0 0 1 4 0a2 2 0 0 1-4 0a2 2 0 0 1-4 0Z" />
  ),
  summer: null,
  autumn: <path d="M0-5C5-3 5 2 0 5C-5 2-5-3 0-5Z" transform="rotate(35)" />,
  winter: <circle r="2.5" />,
};
const SKY_Y = { morning: 58, afternoon: 34, evening: 76 };

function Light({ time }) {
  return time === 'night' ? (
    <path className="moon" d="M170 18a20 20 0 1 0 22 30a17 17 0 0 1-22-30Z" />
  ) : (
    <circle className="sun" cx="168" cy={SKY_Y[time]} r="18" />
  );
}

/**
 * A small decorative landscape for the time of day and season. ``skyOnly`` keeps just the sun or
 * moon, to sit beside a drawing.
 */
export default function Scene({ time, season, festive, skyOnly }) {
  if (skyOnly) {
    return (
      <svg className="scene-sky" viewBox="144 12 52 100" aria-hidden="true" focusable="false">
        <Light time={time} />
      </svg>
    );
  }
  return (
    <svg className="scene" viewBox="0 0 240 110" aria-hidden="true" focusable="false">
      <Light time={time} />
      <g className="pieces">
        {SHAPES[season] &&
          SPOTS.map(([x, y]) => (
            <g key={x} transform={`translate(${x} ${y})`}>
              {SHAPES[season]}
            </g>
          ))}
      </g>
      {festive && (
        <g className="confetti">
          {SPOTS.map(([x, y], index) => (
            <rect
              key={x}
              className={`tone-${(index % 5) + 1}`}
              x={x + 10}
              y={y - 10}
              width="5"
              height="8"
              rx="1"
            />
          ))}
        </g>
      )}
      <path className="hill-far" d="M0 92Q60 56 124 84T240 72V110H0Z" />
      <path className="hill-near" d="M0 104Q72 78 150 98T240 92V110H0Z" />
    </svg>
  );
}
