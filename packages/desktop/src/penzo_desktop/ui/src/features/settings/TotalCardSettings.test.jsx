import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import TotalCardSettings from './TotalCardSettings.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

describe('TotalCardSettings', () => {
  it('shows nothing without Pro', async () => {
    const calls = mockApi({
      'GET /api/v1/total-currencies': { available: false, currencies: [], hidden: [] },
    });
    const { container } = render(<TotalCardSettings />);
    await waitFor(() => expect(calls.length).toBeGreaterThan(0));
    expect(container).toBeEmptyDOMElement();
  });
});
