import { StrictMode, useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import DateField from './DateField.jsx';

function Sample({ start = '' }) {
  const [born, setBorn] = useState(start);
  return (
    <form aria-label="Sample">
      <DateField label="Born" value={born} onChange={setBorn} required />
      <output>{born}</output>
      <button type="submit">Save</button>
    </form>
  );
}

const setup = (start) => render(<Sample start={start} />, { wrapper: StrictMode });
const open = () => userEvent.click(screen.getByRole('button', { name: 'Open calendar' }));

describe('DateField', () => {
  it('takes a typed date and explains a wrong one', async () => {
    const { container } = setup();
    const input = screen.getByLabelText('Born');
    await userEvent.type(input, '31/02/1990');
    await userEvent.click(screen.getByRole('button', { name: 'Save' }));

    expect(input).toHaveAccessibleDescription(/dd\/mm\/yyyy/);

    await userEvent.clear(input);
    await userEvent.type(input, '17/5/1990');

    expect(screen.getByRole('status')).toHaveTextContent('1990-05-17');
    expect(await axe(container)).toHaveNoViolations();
  });

  it('puts in the slashes as digits are typed, and lets them be deleted', async () => {
    setup();
    const input = screen.getByLabelText('Born');
    await userEvent.type(input, '3006');

    expect(input).toHaveValue('30/06/');

    await userEvent.type(input, '{Backspace}{Backspace}{Backspace}');

    expect(input).toHaveValue('30/');

    await userEvent.type(input, '061991');

    expect(input).toHaveValue('30/06/1991');
    expect(screen.getByRole('status')).toHaveTextContent('1991-06-30');
  });

  it('splits pasted digits into a date', async () => {
    setup();
    await userEvent.click(screen.getByLabelText('Born'));
    await userEvent.paste('30061991');

    expect(screen.getByLabelText('Born')).toHaveValue('30/06/1991');
  });

  it('picks a day with the calendar and the keyboard', async () => {
    const { container } = setup('1990-05-17');
    await open();

    expect(screen.getByRole('button', { name: '17 May 1990' })).toHaveFocus();
    expect(await axe(container)).toHaveNoViolations();

    await userEvent.keyboard('{ArrowRight}{Enter}');

    expect(screen.getByLabelText('Born')).toHaveValue('18/05/1990');
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('opens from the text box, leaving it ready for typing', async () => {
    setup('1990-05-17');
    const input = screen.getByLabelText('Born');
    await userEvent.click(input);

    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(input).toHaveFocus();

    await userEvent.keyboard('{Escape}');

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('jumps to another year and closes on Escape', async () => {
    setup('1990-05-17');
    await open();
    await userEvent.selectOptions(screen.getByLabelText('Year'), '1985');

    expect(screen.getByRole('button', { name: '17 May 1985' })).toBeInTheDocument();

    await userEvent.keyboard('{Escape}');

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('opens upwards on a page with no room below', async () => {
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockReturnValue({
      top: window.innerHeight - 40,
      bottom: window.innerHeight - 2,
    });
    setup();
    await open();

    expect(screen.getByRole('dialog')).toHaveStyle({ top: 'auto', bottom: 'calc(100% + 4px)' });
    vi.restoreAllMocks();
  });

  it('slides a calendar that sticks out of the window back inside it', async () => {
    vi.spyOn(document.documentElement, 'clientWidth', 'get').mockReturnValue(400);
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockReturnValue({
      left: 200,
      right: 504,
    });
    setup();
    await open();

    expect(screen.getByRole('dialog').style.translate).toBe('-104px');
    vi.restoreAllMocks();
  });
});
