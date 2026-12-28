import { useLayoutEffect, useRef } from 'react';

const GAP = 4;

// Slides a box that sticks out of the window back inside it, so the page never scrolls sideways.
function keepInWindow(box) {
  box.style.translate = '';
  const { left, right } = box.getBoundingClientRect();
  const shift = Math.max(-left, Math.min(0, document.documentElement.clientWidth - right));
  if (shift) box.style.translate = `${shift}px`;
}

/**
 * Opens a calendar or list downwards or upwards, whichever has room. Inside a popup window it
 * would be clipped by the part that scrolls, so there it is also lifted out, and opens upwards
 * rather than cover the buttons. `find` returns `[anchor, box]`.
 */
export function useFitPopup(open, find) {
  // Chosen once for each opening, so a list does not jump sides as it narrows.
  const upward = useRef(null);
  // Every render, because narrowing a list changes its height.
  useLayoutEffect(() => {
    if (!open) {
      upward.current = null;
      return undefined;
    }
    const [anchor, box] = find();
    if (!box) return undefined;
    const dialog = box.closest('dialog');
    const place = () => {
      const at = anchor.getBoundingClientRect();
      const buttons = dialog?.querySelector('.form-actions');
      const floor = buttons?.getBoundingClientRect().top ?? window.innerHeight;
      const need = box.offsetHeight + GAP;
      // A page cannot scroll above its top, so there it only goes up if all of it fits.
      upward.current ??=
        need > floor - at.bottom && (dialog ? at.top > floor - at.bottom : at.top >= need);
      const up = upward.current;
      if (!dialog) {
        // On a page it stays in the flow and scrolls with its field.
        Object.assign(box.style, {
          margin: up ? '0' : '',
          top: up ? 'auto' : '',
          bottom: up ? `calc(100% + ${GAP}px)` : '',
        });
        keepInWindow(box);
        return;
      }
      Object.assign(box.style, {
        position: 'fixed',
        margin: '0',
        right: 'auto',
        left: `${at.left}px`,
        top: up ? 'auto' : `${at.bottom + GAP}px`,
        bottom: up ? `${window.innerHeight - at.top + GAP}px` : 'auto',
      });
      // A list is as wide as its dropdown; the calendar keeps its own width.
      if (box.matches('.listbox')) box.style.width = `${at.width}px`;
      keepInWindow(box);
    };
    place();
    window.addEventListener('resize', place);
    document.addEventListener('scroll', place, true);
    return () => {
      window.removeEventListener('resize', place);
      document.removeEventListener('scroll', place, true);
    };
  });
}
