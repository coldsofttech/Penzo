import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import LayoutNote from './LayoutNote.jsx';

test('names the saved format', () => {
  const staged = { layout: 'saved', format_id: 'f' };
  render(<LayoutNote staged={staged} formats={[{ id: 'f', name: 'Mine' }]} />);
  expect(screen.getByText(/saved format/)).toBeInTheDocument();
  expect(screen.getByText('Mine')).toBeInTheDocument();
  expect(screen.queryByRole('button')).not.toBeInTheDocument();
});

test("says nothing about a bank's layout", () => {
  const { container } = render(<LayoutNote staged={{ layout: 'profile' }} formats={[]} />);
  expect(container).toBeEmptyDOMElement();
});
