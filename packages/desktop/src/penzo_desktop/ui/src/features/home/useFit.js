import { useLayoutEffect, useState } from 'react';

// Shown whole or not at all.
const WHOLE = 'li, p, dl > div, h3, button, svg, tr, figure, .donut, [role="img"]';

// Marks what reaches below `bottom`, going inside groups so that the parts that fit stay.
function mark(parent, bottom) {
  let clipped = false;
  for (const child of parent.children) {
    // A dialog floats over the page, so the box does not limit it.
    if (child.matches('dialog')) continue;
    if (child.getBoundingClientRect().bottom <= bottom + 0.5) continue;
    if (child.matches(WHOLE) || !child.children.length) {
      child.setAttribute('data-clipped', '');
      clipped = true;
    } else clipped = mark(child, bottom) || clipped;
  }
  return clipped;
}

/** Hides what does not fit in the box, and says whether anything was left out. */
export function useFit(box) {
  const [clipped, setClipped] = useState(false);
  useLayoutEffect(() => {
    if (!window.ResizeObserver) return undefined;
    const node = box.current;
    const fit = () => {
      for (const each of node.querySelectorAll('[data-clipped]')) {
        each.removeAttribute('data-clipped');
      }
      setClipped(mark(node, node.getBoundingClientRect().bottom));
    };
    const resized = new ResizeObserver(fit);
    resized.observe(node);
    // Content arrives, and changes, without the box changing size.
    const changed = new MutationObserver(fit);
    changed.observe(node, { childList: true, subtree: true, characterData: true });
    fit();
    return () => {
      resized.disconnect();
      changed.disconnect();
    };
  }, [box]);
  return clipped;
}
