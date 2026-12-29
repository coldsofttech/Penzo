import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getSpending } from '../../api/transactions/index.js';
import ChartSettings from './ChartSettings.jsx';
import { CHART_DEFAULTS } from './sizes.js';

vi.mock('../../api/transactions/index.js', () => ({ getSpending: vi.fn() }));

beforeEach(() => getSpending.mockResolvedValue([{ currency: 'USD' }]));

it('saves the chart, grouping, currency and details choices', async () => {
  const onChange = vi.fn();
  const user = userEvent.setup();
  const { container } = render(
    <ChartSettings
      title="Spending chart"
      range={{}}
      settings={CHART_DEFAULTS}
      onChange={onChange}
      onClose={vi.fn()}
    />,
  );

  await user.click(screen.getByRole('checkbox', { name: 'Show details' }));
  await user.click(screen.getByRole('button', { name: 'Merchants' }));
  expect((await axe(container)).violations).toEqual([]);
  await user.click(screen.getByRole('button', { name: 'Bar' }));
  expect(screen.queryByRole('checkbox')).toBeNull();
  await user.click(screen.getByRole('button', { name: /save/i }));

  expect(onChange).toHaveBeenCalledWith(
    expect.objectContaining({ kind: 'bar', by: 'merchant', details: false }),
  );
});
