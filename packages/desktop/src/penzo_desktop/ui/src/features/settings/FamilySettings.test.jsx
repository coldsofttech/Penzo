import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import { getSession, setFamilyTransfers } from '../../api/families/index.js';
import FamilySettings from './FamilySettings.jsx';

vi.mock('../../api/families/index.js');

const show = () =>
  render(<FamilySettings taxRegion="GB" familyTransfers={false} onSession={() => {}} />);
const button = (name) => screen.getByRole('button', { name });

describe('FamilySettings', () => {
  it('shows whether transfers are on', async () => {
    const { container } = show();

    expect(button('Off')).toHaveAttribute('aria-pressed', 'true');
    expect(button('On')).toHaveAttribute('aria-pressed', 'false');
    expect(await axe(container)).toHaveNoViolations();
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
