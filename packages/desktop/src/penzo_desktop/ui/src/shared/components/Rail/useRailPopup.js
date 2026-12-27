import { useState } from 'react';

const GAP = 12;
const EDGE = 8;

/**
 * A drop-down beside a rail control, level with its foot. It closes on Escape, when focus leaves
 * the element given `containerProps`, and when its control is pressed again.
 */
export default function useRailPopup() {
  // Where the drop-down goes while it is open.
  const [place, setPlace] = useState(null);
  const close = () => setPlace(null);
  /** Opens or closes from the control's click, and says whether it opened. */
  const toggle = (event) => {
    if (place) {
      close();
      return false;
    }
    const control = event.currentTarget.getBoundingClientRect();
    setPlace({
      left: control.right + GAP,
      bottom: Math.max(window.innerHeight - control.bottom, EDGE),
    });
    return true;
  };
  const containerProps = {
    role: 'presentation',
    onBlur: (event) => {
      if (!event.currentTarget.contains(event.relatedTarget)) close();
    },
    onKeyDown: (event) => {
      if (event.key !== 'Escape' || !place) return;
      // The control takes focus back, so it is not lost with the drop-down.
      event.currentTarget.querySelector('button')?.focus();
      close();
    },
  };
  return { place, toggle, close, containerProps };
}
