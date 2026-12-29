import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test } from 'vitest';
import PendingFailures from './PendingFailures.jsx';

const failure = (name) => ({ key: name, name, message: 'Already exists.' });

test('shows one refusal on its own row', () => {
  render(<PendingFailures failures={[failure('Pets')]} />);
  expect(screen.getByRole('alert')).toHaveTextContent('Pets: Already exists.');
  expect(screen.queryByRole('list')).toBeNull();
});

test('keeps several refusals closed until opened', async () => {
  render(<PendingFailures failures={[failure('Pets'), failure('Boats')]} />);
  const list = screen.getByRole('list', { hidden: true });
  expect(list).not.toBeVisible();
  await userEvent.click(screen.getByText('2 not done'));
  expect(list).toBeVisible();
});
