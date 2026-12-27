import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import FileStep from './FileStep.jsx';

const flow = {
  accountId: 'a1',
  setAccountId: vi.fn(),
  chooseFile: vi.fn(),
  pdf: {},
  sections: [],
  section: '',
  yearProblem: '',
  year: '',
  setSection: vi.fn(),
  setYear: vi.fn(),
};
const step = (changes) => (
  <FileStep
    accounts={[]}
    flow={{ ...flow, ...changes }}
    queue={{}}
    onCancel={vi.fn()}
    onNext={vi.fn()}
  />
);

describe('FileStep', () => {
  it('asks for a section only when the file covers several accounts', async () => {
    const { rerender } = render(step());
    expect(screen.queryByLabelText('Section of the file')).toBeNull();

    rerender(step({ sections: ['Personal Account', 'Pot: Holiday'] }));
    await userEvent.selectOptions(screen.getByLabelText('Section of the file'), 'Pot: Holiday');

    expect(flow.setSection).toHaveBeenCalledWith('Pot: Holiday');
  });

  it('asks for the year only when the dates have none', async () => {
    const { rerender } = render(step());
    expect(screen.queryByLabelText('Year the statement ends')).toBeNull();

    rerender(step({ yearProblem: 'Choose the year it ends in.' }));
    const year = String(new Date().getFullYear() - 1);
    await userEvent.selectOptions(screen.getByLabelText('Year the statement ends'), year);

    expect(flow.setYear).toHaveBeenCalledWith(year);
  });
});
