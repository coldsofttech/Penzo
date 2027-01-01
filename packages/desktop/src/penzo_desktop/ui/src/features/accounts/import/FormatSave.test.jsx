import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import FormatSave from './FormatSave.jsx';

const account = { institution: 'Monzo', type: 'savings' };

test.each([
  [null, null, false],
  ['monzo', 'savings', false],
  ['HSBC', null, true],
  [null, 'credit', true],
])('for bank %s and type %s it warns: %s', (institution, type, warns) => {
  const value = { saving: true, name: 'Mine', institution, account_type: type };
  render(<FormatSave account={account} institutions={[]} value={value} onChange={() => {}} />);
  expect(Boolean(screen.queryByRole('status'))).toBe(warns);
});
