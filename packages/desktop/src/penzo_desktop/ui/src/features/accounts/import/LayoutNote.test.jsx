import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import LayoutNote from './LayoutNote.jsx';

test('names the saved format and offers to change the columns', async () => {
  const onChange = vi.fn();
  const staged = { layout: 'saved', format_id: 'f' };
  render(<LayoutNote staged={staged} formats={[{ id: 'f', name: 'Mine' }]} onChange={onChange} />);
  expect(screen.getByText(/saved format .Mine./)).toBeInTheDocument();
  await userEvent.setup().click(screen.getByRole('button', { name: 'Change columns' }));
  expect(onChange).toHaveBeenCalled();
});
