import { describe, expect, it, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import { DEFAULT_COLOURS } from '../../shared/moneyColours.js';
import MoneyColourSettings from './MoneyColourSettings.jsx';

describe('MoneyColourSettings', () => {
  it('picks a colour for one kind and keeps the others', async () => {
    const onColours = vi.fn();
    const { container } = render(
      <MoneyColourSettings colours={DEFAULT_COLOURS} onColours={onColours} />,
    );
    const out = within(screen.getByRole('radiogroup', { name: 'Money out colour' }));

    expect(out.getByRole('radio', { name: 'Grey' })).toBeChecked();
    await userEvent.click(out.getByRole('radio', { name: 'Red' }));
    expect(onColours).toHaveBeenCalledWith({ in: 'green', out: 'red', transfer: 'blue' });
    expect(await axe(container)).toHaveNoViolations();
  });
});
