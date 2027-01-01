import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Markdown } from './Markdown.jsx';
import { parseMarkdown } from './parseMarkdown.js';

describe('Markdown', () => {
  it('renders blocks and pictures, and shows HTML as text', () => {
    const text = [
      '## Title',
      '1. One **bold**',
      '2. Two',
      '',
      '![Shot](images/a.webp)',
      '<script>alert(1)</script>',
    ].join('\n');
    const { container } = render(<Markdown blocks={parseMarkdown(text)} source="penzo" />);
    expect(screen.getByRole('heading', { name: 'Title' })).toBeInTheDocument();
    expect(screen.getAllByRole('listitem')).toHaveLength(2);
    expect(screen.getByRole('img', { name: 'Shot' })).toHaveAttribute(
      'src',
      '/api/v1/guides/penzo/images/a.webp',
    );
    expect(container.querySelector('script')).toBeNull();
    expect(screen.getByText('<script>alert(1)</script>')).toBeInTheDocument();
  });
});
