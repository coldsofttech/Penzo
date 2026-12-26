import { StrictMode, useState } from 'react';
import { describe, expect, it } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import RecoveryKeyField from './RecoveryKeyField.jsx';

function Sample() {
  const [key, setKey] = useState('');
  return <RecoveryKeyField label="Recovery key" value={key} onChange={setKey} />;
}

describe('RecoveryKeyField', () => {
  it('groups what is typed and keeps the caret while editing', async () => {
    const { container } = render(<Sample />, { wrapper: StrictMode });
    const input = screen.getByLabelText('Recovery key');
    await userEvent.type(input, 'abcd efgh-ij');

    expect(input).toHaveValue('ABCD-EFGH-IJ');
    expect(await axe(container)).toHaveNoViolations();

    await userEvent.type(input, 'z', { initialSelectionStart: 2, initialSelectionEnd: 2 });

    expect(input).toHaveValue('ABZC-DEFG-HIJ');
    expect(input.selectionStart).toBe(3);
  });

  it('takes a whole pasted key and nothing beyond it', async () => {
    render(<Sample />, { wrapper: StrictMode });
    await userEvent.click(screen.getByLabelText('Recovery key'));
    await userEvent.paste(` ${'abcd'.repeat(9)} `);

    expect(screen.getByLabelText('Recovery key')).toHaveValue(Array(8).fill('ABCD').join('-'));
  });
});
