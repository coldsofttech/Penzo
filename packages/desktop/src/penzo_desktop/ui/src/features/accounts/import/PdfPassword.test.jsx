import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { forgetPassword, hasPassword } from '../../../api/importers/index.js';
import PdfPassword from './PdfPassword.jsx';

vi.mock('../../../api/importers/index.js', () => ({
  hasPassword: vi.fn(),
  forgetPassword: vi.fn(),
}));

const pdf = { value: '', remember: false, problem: '', setValue: vi.fn(), setRemember: vi.fn() };
const file = { name: 'jan.PDF' };

describe('PdfPassword', () => {
  beforeEach(() => {
    hasPassword.mockResolvedValue({ saved: false });
    forgetPassword.mockResolvedValue(null);
  });

  it('asks for the password only when the file needs one', () => {
    const { rerender } = render(<PdfPassword pdf={pdf} file={file} accountId="a1" />);
    expect(screen.queryByLabelText('PDF password')).toBeNull();

    const locked = { ...pdf, problem: 'This PDF needs a password.' };
    rerender(<PdfPassword pdf={locked} file={file} accountId="a1" />);

    expect(screen.getByLabelText('PDF password')).toBeTruthy();
    expect(screen.getByLabelText('Remember it for this account').checked).toBe(false);
  });

  it('forgets a saved password', async () => {
    hasPassword.mockResolvedValue({ saved: true });
    render(<PdfPassword pdf={pdf} file={file} accountId="a1" />);

    await userEvent.click(await screen.findByRole('button', { name: 'Forget it' }));

    expect(forgetPassword).toHaveBeenCalledWith('a1');
    expect(screen.queryByText(/saved for this account/)).toBeNull();
  });
});
