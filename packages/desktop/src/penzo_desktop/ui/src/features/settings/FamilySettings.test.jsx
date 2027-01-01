import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import { listCurrencies } from '../../api/accounts/index.js';
import { getSession, setFamilyMainCurrency, setFamilyTransfers } from '../../api/families/index.js';
import FamilySettings from './FamilySettings.jsx';

vi.mock('../../api/families/index.js');
vi.mock('../../api/accounts/index.js', () => ({ listCurrencies: vi.fn() }));

const show = () => {
  listCurrencies.mockResolvedValue(['GBP', 'INR']);
  return render(
    <FamilySettings
      taxRegion="UK"
      mainCurrency="GBP"
      familyTransfers={false}
      onSession={() => {}}
    />,
  );
};
const button = (name) => screen.getByRole('button', { name });

describe('FamilySettings', () => {
  it('shows whether transfers are on', async () => {
    const { container } = show();

    expect(button('Off')).toHaveAttribute('aria-pressed', 'true');
    expect(button('On')).toHaveAttribute('aria-pressed', 'false');
    expect(await axe(container)).toHaveNoViolations();
  });

  it('saves the chosen main currency', async () => {
    setFamilyMainCurrency.mockResolvedValue();
    getSession.mockResolvedValue({});
    show();

    await screen.findByRole('option', { name: 'INR' });
    await userEvent.selectOptions(screen.getByRole('combobox', { name: 'Main currency' }), 'INR');

    expect(setFamilyMainCurrency).toHaveBeenCalledWith('INR');
  });

  it('saves only a changed choice', async () => {
    setFamilyTransfers.mockResolvedValue();
    getSession.mockResolvedValue({});
    show();

    await userEvent.click(button('Off'));
    expect(setFamilyTransfers).not.toHaveBeenCalled();
    await userEvent.click(button('On'));
    expect(setFamilyTransfers).toHaveBeenCalledWith(true);
  });
});
