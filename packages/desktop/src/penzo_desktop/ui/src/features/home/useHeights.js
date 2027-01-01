import { useLayoutEffect, useState } from 'react';

/** How tall each widget in the grid is drawn, by its id. `shown` names those on the page. */
export function useHeights(grid, shown) {
  const [heights, setHeights] = useState({});
  useLayoutEffect(() => {
    if (!window.ResizeObserver) return undefined;
    const bodies = [...grid.current.querySelectorAll('[data-widget] > .home-slot-body')];
    const observer = new ResizeObserver(() =>
      setHeights(
        Object.fromEntries(
          bodies.map((body) => [body.parentElement.dataset.widget, body.offsetHeight]),
        ),
      ),
    );
    bodies.forEach((body) => observer.observe(body));
    return () => observer.disconnect();
  }, [grid, shown]);
  return heights;
}
