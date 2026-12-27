import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import ConfirmStep from './ConfirmStep.jsx';

const row = { include: true, amount: '1.00', duplicate: false };

test('rows already saved are asked about, and skipped unless added again', async () => {
  const save = vi.fn();
  const staged = { exponent: 2, symbol: '£', decimal_separator: '.', thousands_separator: ',' };
  const flow = { staged, rows: [row, { ...row, duplicate: true }], save };
  const user = userEvent.setup();
  render(<ConfirmStep flow={flow} account={{ name: 'Everyday' }} />);
  const start = () => user.click(screen.getByRole('button', { name: 'Import 2 transaction(s)' }));

  await start();
  expect(save).not.toHaveBeenCalled();
  await user.click(screen.getByRole('button', { name: 'Skip them' }));
  expect(save).toHaveBeenLastCalledWith({ skipDuplicates: true });

  await start();
  await user.click(screen.getByRole('button', { name: 'Add them again' }));
  expect(save).toHaveBeenLastCalledWith(undefined);
});
