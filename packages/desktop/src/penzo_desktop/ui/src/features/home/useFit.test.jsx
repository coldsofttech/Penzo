import { render, screen } from '@testing-library/react';
import { useRef } from 'react';
import { afterEach, expect, it, vi } from 'vitest';
import { useFit } from './useFit.js';

function Box() {
  const box = useRef(null);
  const clipped = useFit(box);
  return (
    <div ref={box} data-bottom="100">
      <ul data-bottom="150">
        <li data-bottom="80">first</li>
        <li data-bottom="150">second</li>
      </ul>
      <dialog open data-bottom="500">
        <p data-bottom="500">settings</p>
      </dialog>
      {clipped && <span>left out</span>}
    </div>
  );
}

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

it('hides the rows that do not fit and keeps those that do', () => {
  vi.stubGlobal(
    'ResizeObserver',
    class {
      observe() {}
      disconnect() {}
    },
  );
  vi.spyOn(Element.prototype, 'getBoundingClientRect').mockImplementation(function () {
    return { bottom: Number(this.dataset.bottom ?? 0) };
  });
  render(<Box />);

  expect(screen.getByText('first')).not.toHaveAttribute('data-clipped');
  expect(screen.getByText('second')).toHaveAttribute('data-clipped');
  expect(screen.getByText('left out')).toBeInTheDocument();
  expect(screen.getByText('settings')).not.toHaveAttribute('data-clipped');
});
