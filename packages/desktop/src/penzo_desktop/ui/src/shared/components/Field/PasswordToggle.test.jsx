import { fireEvent, render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import Field from './Field.jsx';

test('a password can be shown and hidden again', () => {
  render(<Field label="Password" type="password" value="secret" onChange={() => {}} />);
  const input = screen.getByLabelText('Password');
  expect(input.type).toBe('password');
  fireEvent.click(screen.getByRole('button', { name: 'Show password' }));
  expect(input.type).toBe('text');
  fireEvent.click(screen.getByRole('button', { name: 'Hide password' }));
  expect(input.type).toBe('password');
});

test('other fields have no eye button', () => {
  render(<Field label="Name" value="" onChange={() => {}} />);
  expect(screen.queryByRole('button')).toBeNull();
});
