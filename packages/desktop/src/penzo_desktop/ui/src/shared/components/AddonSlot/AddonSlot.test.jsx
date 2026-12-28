import { render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import { listAddonUis } from '../../../api/addons/index.js';
import AddonSlot from './AddonSlot.jsx';
import { loadAddon } from './loadAddons.js';

vi.mock('../../../api/addons/index.js', () => ({
  listAddonUis: vi.fn(),
  addonFileUrl: (name, path) => `/${name}/${path}`,
}));

const item = { name: 'sample', script: 'index.js', style: 'index.css', slots: ['money'] };

afterEach(() => vi.resetAllMocks());

test('loads the add-on that fills a slot, with its stylesheet', async () => {
  listAddonUis.mockResolvedValue({ items: [item] });
  const module = { contract: 1, mount: () => {} };
  const load = vi.fn().mockResolvedValue(module);
  expect(await loadAddon('money', load)).toBe(module);
  expect(load).toHaveBeenCalledWith('/sample/index.js');
  expect(document.querySelector('link[data-addon-style="/sample/index.css"]')).not.toBeNull();
});

test('counts a missing, broken or unknown add-on as none', async () => {
  listAddonUis.mockResolvedValue({ items: [item] });
  expect(await loadAddon('other', vi.fn())).toBeNull();
  expect(await loadAddon('money', vi.fn().mockRejectedValue(new Error('broken')))).toBeNull();
  expect(await loadAddon('money', vi.fn().mockResolvedValue({ contract: 2 }))).toBeNull();
});

test('shows the fallback when no add-on fills the slot', async () => {
  listAddonUis.mockResolvedValue({ items: [] });
  render(<AddonSlot slot="money" props={{}} fallback={<p>Totals</p>} />);
  await waitFor(() => expect(listAddonUis).toHaveBeenCalled());
  expect(screen.getByText('Totals')).toBeInTheDocument();
});
