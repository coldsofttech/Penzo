import { render, screen } from '@testing-library/react';
import { axe } from 'vitest-axe';
import { describe, expect, it } from 'vitest';
import { GuideTopic } from './GuideTopic.jsx';

const BODY = 'Lists **your** accounts.\n\n## Add one\n\n1. Choose it.\n\n> View only.';
const TOPIC = { id: 'accounts', title: 'Accounts', parts: [{ source: 'penzo', body: BODY }] };

describe('GuideTopic', () => {
  it('heads the topic with its title and opening line', async () => {
    const { container } = render(<GuideTopic topic={TOPIC} />);
    expect(screen.getByRole('heading', { level: 2, name: 'Accounts' })).toBeTruthy();
    expect(container.querySelector('.card-heading').textContent).toContain('Lists your accounts.');
    expect(screen.getByRole('heading', { level: 3, name: 'Add one' })).toBeTruthy();
    expect(screen.getByText('View only.')).toBeTruthy();
    expect((await axe(container)).violations).toEqual([]);
  });
});
