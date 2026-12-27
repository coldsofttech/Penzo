import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import RecoveryKey from './RecoveryKey.jsx';

test('copies the recovery key', async () => {
  const user = userEvent.setup();
  const writeText = vi.spyOn(navigator.clipboard, 'writeText');
  render(<RecoveryKey familyName="Home" recoveryKey="AAAA-BBBB" onConfirmed={() => {}} />);

  await user.click(screen.getByRole('button', { name: 'Copy recovery key' }));

  expect(writeText).toHaveBeenCalledWith('AAAA-BBBB');
  expect(screen.getByText('Copied.')).toBeTruthy();
});
