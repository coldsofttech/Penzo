import { afterEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import PlansScreen from './PlansScreen.jsx';
import { UpgradeContext } from '../../shared/upgrade.js';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const count = (free, pro = null) => ({ free, pro });
const accounts = { current: 1, savings: 2, credit: 1 };
const PLANS = {
  limits: {
    families: 1,
    custom_institutions: 5,
    custom_merchants: 5,
    custom_categories: 5,
    subcategories: 5,
    profiles: { adult: 2, junior: 1 },
    accounts: { adult: accounts, junior: accounts },
  },
  content: {
    institutions: count(15, 32),
    categories: count(8),
    subcategories: count(31),
    icons: count(41, 2078),
    avatars: count(10, 20),
    merchant_types: count(6, 19),
    merchants: count(40),
    rules: count(26),
  },
};

it('compares the plans and leads to the license', async () => {
  mockApi({
    'GET /api/v1/license/plans': PLANS,
    'GET /api/v1/license': { active: false, type: null },
  });
  const onViewLicense = vi.fn();
  const { container } = render(<PlansScreen onViewLicense={onViewLicense} />);

  await userEvent.click(await screen.findByRole('button', { name: 'Upgrade to Pro' }));

  expect(onViewLicense).toHaveBeenCalledOnce();
  expect(screen.getByRole('row', { name: /Category icons/ })).toHaveTextContent('2,078');
  expect(screen.getByRole('row', { name: /files at once/ })).toHaveTextContent('Not included');
  expect(screen.getByRole('row', { name: /fee on your transfers/ })).not.toHaveTextContent(
    'Not included',
  );
  expect(screen.getByRole('row', { name: /Frankfurter/ })).toHaveTextContent('Included');
  expect(screen.getByRole('row', { name: /built-in categorisation rules/ })).toHaveTextContent(
    'Basic: 26 rules',
  );
  expect(screen.getByRole('row', { name: /Tailscale or Cloudflared/ })).toHaveTextContent(
    'Not included',
  );
  expect(screen.getByRole('row', { name: /your own rules/ })).toHaveTextContent('Not included');
  expect(screen.getByRole('row', { name: /transactions to CSV/ })).not.toHaveTextContent(
    'Not included',
  );
  expect(screen.getByRole('row', { name: /profiles per family/ })).toHaveTextContent('2 / 1');
  expect(screen.getAllByRole('table')).toHaveLength(4);
  expect(screen.getAllByRole('columnheader', { name: /Your plan/ })).toHaveLength(4);
  expect(await axe(container)).toHaveNoViolations();
});

const prompt = (upgrade) =>
  render(
    <UpgradeContext value={upgrade}>
      <UpgradePrompt title="Limit" onClose={() => {}}>
        Text
      </UpgradePrompt>
    </UpgradeContext>,
  );

it('opens the plans from an upgrade prompt', async () => {
  const open = vi.fn();
  prompt({ admin: true, open });
  await userEvent.click(screen.getByRole('button', { name: 'See Pro' }));
  expect(open).toHaveBeenCalledOnce();
});

it('tells a member to ask the admin', () => {
  prompt({ admin: false });
  expect(screen.getByText('Ask your Admin about Pro.')).toBeInTheDocument();
  expect(screen.queryByRole('button', { name: 'See Pro' })).toBeNull();
});
