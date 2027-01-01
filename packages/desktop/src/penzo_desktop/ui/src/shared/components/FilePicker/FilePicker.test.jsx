import { fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import FilePicker from './FilePicker.jsx';

test('takes a file by click or by drop', async () => {
  const onFile = vi.fn();
  render(<FilePicker label="Statement" hint="CSV" onFile={onFile} />);
  const file = new File(['x'], 'jan.csv');

  await userEvent.setup().upload(screen.getByLabelText('Statement'), file);
  fireEvent.drop(screen.getByText('CSV'), { dataTransfer: { files: [file] } });

  expect(onFile.mock.calls).toEqual([[file], [file]]);
});
