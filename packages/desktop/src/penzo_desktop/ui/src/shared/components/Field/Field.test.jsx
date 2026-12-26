import { StrictMode, useState } from 'react';
import { describe, expect, it } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Field from './Field.jsx';

function Sample() {
  const [name, setName] = useState('');
  return (
    <form aria-label="Sample">
      <Field label="Name" value={name} onChange={setName} required />
      <Field label="Nickname" value="" onChange={() => {}} required />
      <button type="submit">Save</button>
    </form>
  );
}

describe('Field', () => {
  it('explains a missing value itself and clears it on typing', async () => {
    const { container } = render(<Sample />, { wrapper: StrictMode });
    await userEvent.click(screen.getByRole('button', { name: 'Save' }));

    const name = screen.getByLabelText('Name');
    expect(name).toHaveFocus();
    expect(name).toHaveAttribute('title', '');
    expect(name).toHaveAccessibleDescription('Please fill in this field.');
    expect(await axe(container)).toHaveNoViolations();

    await userEvent.type(name, 'A');

    expect(name).not.toHaveAttribute('aria-invalid');
  });
});
