import { render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { listGuides } from '../../api/guides/index.js';
import { HelpSettings } from './HelpSettings.jsx';

vi.mock('../../api/guides/index.js', () => ({ listGuides: vi.fn(), guideImageUrl: vi.fn() }));

const START = {
  id: 'getting-started',
  title: 'Getting started',
  section: 'Start here',
  parts: [{ source: 'penzo', body: 'Welcome.' }],
};

describe('HelpSettings', () => {
  afterEach(() => vi.resetAllMocks());

  it('opens on Getting started', async () => {
    listGuides.mockResolvedValue({ items: [START] });
    render(<HelpSettings />);
    expect(await screen.findByRole('heading', { name: 'Getting started' })).toBeTruthy();
  });

  it('falls back to the shortcuts when the guide cannot be read', async () => {
    listGuides.mockRejectedValue(new Error('offline'));
    render(<HelpSettings />);
    expect(await screen.findByRole('heading', { name: 'Keyboard shortcuts' })).toBeTruthy();
    expect(screen.getByRole('alert')).toBeTruthy();
  });
});
