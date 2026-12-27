import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import AvatarChoice from './AvatarChoice.jsx';
import { mockApi } from '../../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

describe('AvatarChoice', () => {
  it('says Pro adds more only when no add-on adds avatars', async () => {
    mockApi({ 'GET /api/v1/avatars/locked': [], 'GET /api/v1/avatars/pro': [] });
    render(<AvatarChoice avatars={['star']} value="star" onChange={vi.fn()} />);
    expect(await screen.findByText('Pro adds more avatars.')).toBeTruthy();
  });
});
