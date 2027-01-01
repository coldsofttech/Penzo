import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { axe } from 'vitest-axe';
import { RevealContext } from '../../shared/privacy.js';
import AccountRow from './AccountRow.jsx';

const ACCOUNT = {
  name: 'Main',
  institution: 'Acme',
  type: 'current',
  currency: 'GBP',
  country: 'GB',
  account_number: 'GB82WEST12345698765432',
  sort_code: '040004',
};

const show = (revealed) =>
  render(
    <RevealContext.Provider value={revealed}>
      <ul>
        <AccountRow account={ACCOUNT} />
      </ul>
    </RevealContext.Provider>,
  );

describe('AccountRow', () => {
  it.each([
    [false, '••••', '••••'],
    [true, '•••• 5432', '04-00-04'],
  ])(
    'shows only the ending of the account number, and only when revealed (revealed: %s)',
    async (revealed, number, code) => {
      const { container } = show(revealed);
      expect(screen.getByTitle('Account number')).toHaveProperty('textContent', number);
      expect(screen.getByTitle('Sort code')).toHaveTextContent(code);
      expect(await axe(container)).toHaveNoViolations();
    },
  );
});
