import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import {
  listFormats,
  readStatement,
  saveFormat,
  saveStatement,
  suggestAccount,
} from '../../../api/importers/index.js';
import FieldMap from './FieldMap.jsx';
import FormatPicker from './FormatPicker.jsx';
import ImportPanel from './ImportPanel.jsx';
import ReviewRow from './ReviewRow.jsx';
import { formatMoney, statementBalances } from './review.js';
import { toMinor, toText } from './rows.js';

vi.mock('../../../api/importers/index.js', () => ({
  readStatement: vi.fn(),
  checkBalances: vi.fn(),
  importOptions: vi.fn(),
  saveStatement: vi.fn(),
  suggestAccount: vi.fn(),
  listFormats: vi.fn(),
  saveFormat: vi.fn(),
}));

const accounts = [
  { id: 'a', name: 'Main', currency: 'GBP' },
  { id: 'b', name: 'Savings', currency: 'GBP', institution: 'Monzo' },
];
const mapping = { date: 'Date', description: 'Description', amount: 'Amount' };

test('goes through each step, saving the format and then the rows', async () => {
  suggestAccount.mockResolvedValue({ account_id: 'b' });
  listFormats.mockResolvedValue({ can_save: true, formats: [] });
  readStatement.mockResolvedValue({
    mapping,
    columns: ['Date', 'Description', 'Amount'],
    rows: [{ date: '2026-01-02', description: 'Shop', amount_minor: -400, include: true }],
    currency: 'GBP',
    exponent: 2,
    symbol: '£',
    decimal_separator: '.',
    thousands_separator: ',',
    file_name: 'jan.csv',
    file_sha256: 'hash',
  });
  saveStatement.mockResolvedValue({
    saved: 1,
    rows_read: 1,
    needing_attention: 0,
    duplicates: 0,
    balance_check: { status: 'passed' },
  });
  const user = userEvent.setup();
  const onDone = vi.fn();
  render(<ImportPanel accounts={accounts} onDone={onDone} />);
  const next = () => user.click(screen.getByRole('button', { name: 'Next' }));
  const at = () => screen.getByRole('listitem', { current: 'step' });

  await user.upload(screen.getByLabelText('CSV or PDF statement'), new File(['x'], 'jan.csv'));
  await vi.waitFor(() => expect(screen.getByLabelText('Account')).toHaveValue('b'));
  await next();
  // Detected columns are still shown, not skipped.
  expect(await screen.findByLabelText('Format name')).toHaveValue('Monzo CSV');
  expect(screen.getByRole('combobox', { name: 'Banks & companies' })).toHaveTextContent('Monzo');
  expect(screen.getByRole('combobox', { name: 'Account types' })).toHaveTextContent(
    'Any account type',
  );
  expect(at()).toHaveTextContent('Columns');
  await next();
  expect(saveFormat.mock.calls[0][0]).toMatchObject({
    name: 'Monzo CSV',
    institution: 'Monzo',
    account_type: null,
    mapping,
  });

  const amount = await screen.findByLabelText('Amount, row 1');
  await user.clear(amount);
  await user.type(amount, '-4.50');
  // Back to the columns and forward again keeps the edit.
  await user.click(screen.getByRole('button', { name: 'Columns' }));
  expect(screen.queryByRole('button', { name: 'Review' })).not.toBeInTheDocument();
  await next();
  expect(screen.getByLabelText('Amount, row 1')).toHaveValue('-4.50');
  await next();
  expect(at()).toHaveTextContent('Import');
  await user.click(screen.getByRole('button', { name: 'Import 1 transaction(s)' }));

  expect(await screen.findByText(/Saved 1 transaction/)).toBeInTheDocument();
  await user.click(screen.getByRole('button', { name: 'Go to Savings' }));
  expect(onDone).toHaveBeenCalledWith('b');
  expect(saveStatement.mock.calls[0][0]).toMatchObject({
    account_id: 'b',
    rows: [{ date: '2026-01-02', amount_minor: -450 }],
  });
});

test('amounts keep every penny and refuse what is not an amount', () => {
  expect(toText(-5, 2)).toBe('-0.05');
  expect(toMinor('-1,234.5', 2)).toBe(-123450);
  expect(toMinor('12', 0)).toBe(12);
  expect(toMinor('1.005', 2)).toBeNull();
  expect(toMinor('abc', 2)).toBeNull();
});

test('balances follow the order in which the running balance adds up', () => {
  const rows = [
    { line: 2, date: '2026-01-02', amount_minor: -100, balance_minor: 600 },
    { line: 3, date: '2026-01-02', amount_minor: 200, balance_minor: 700 },
  ];
  expect(statementBalances(rows)).toEqual({ opening: 500, closing: 600 });
  expect(statementBalances([{ line: 2, amount_minor: -1 }])).toEqual({
    opening: null,
    closing: null,
  });
});

test('money shows the symbol and separators of its currency', () => {
  const euro = { symbol: '€', exponent: 2, decimal_separator: ',', thousands_separator: '.' };
  expect(formatMoney(-125000050, euro)).toBe('-€1.250.000,50');
  expect(formatMoney(5, { ...euro, symbol: 'CHF' })).toBe('CHF 0,05');
});

test('a row date is picked with the app’s own calendar', async () => {
  const onChange = vi.fn();
  const row = { key: 0, date: '2026-01-02', description: '', amount: '1', include: true };
  const user = userEvent.setup();
  render(
    <table>
      <tbody>
        <ReviewRow row={row} number={1} exponent={2} onChange={onChange} onRemove={() => {}} />
      </tbody>
    </table>,
  );

  const box = screen.getByLabelText('Date, row 1');
  expect(box).toHaveValue('02/01/2026');
  await user.click(box);
  await user.click(screen.getByRole('button', { name: /\b5 January 2026/ }));
  expect(onChange).toHaveBeenCalledWith({ ...row, date: '2026-01-05' });
});

test('saved formats are picked from one row, shown only when there are any', async () => {
  const onSelect = vi.fn();
  const format = { id: 'f', name: 'Monzo CSV', institution: null, mapping, editable: true };
  const props = { selected: '', onSelect };
  const { rerender } = render(<FormatPicker formats={[]} {...props} />);
  expect(screen.queryByRole('combobox')).not.toBeInTheDocument();

  const user = userEvent.setup();
  rerender(<FormatPicker formats={[format]} {...props} />);
  await user.click(screen.getByRole('combobox', { name: 'Saved formats' }));
  await user.click(screen.getByRole('option', { name: 'Monzo CSV' }));
  expect(onSelect).toHaveBeenLastCalledWith('f');
  await user.click(screen.getByRole('button', { name: 'New mapping' }));
  expect(onSelect).toHaveBeenLastCalledWith('');
});

test('optional fields are added and removed, showing a value from the file', async () => {
  const onChange = vi.fn();
  const props = { split: false, columns: ['Ref'], sample: [['tx_1']], onChange };
  const user = userEvent.setup();
  const { rerender } = render(<FieldMap mapping={{}} {...props} />);
  expect(screen.queryByRole('combobox', { name: 'Transaction ID' })).not.toBeInTheDocument();

  await user.click(screen.getByRole('button', { name: 'Transaction ID' }));
  await user.click(screen.getByRole('combobox', { name: 'Transaction ID' }));
  await user.click(screen.getByRole('option', { name: 'Ref' }));
  expect(onChange).toHaveBeenLastCalledWith({ transaction_id: 'Ref' });

  rerender(<FieldMap mapping={{ transaction_id: 'Ref' }} {...props} />);
  expect(screen.getByText('tx_1')).toBeInTheDocument();
  await user.click(screen.getByRole('button', { name: 'Remove Transaction ID' }));
  expect(onChange).toHaveBeenLastCalledWith({ transaction_id: '' });
});

test('the sample values come from the row picked', async () => {
  const user = userEvent.setup();
  const props = { split: false, columns: ['Ref'], sample: [['first'], ['second']] };
  render(<FieldMap mapping={{ date: 'Ref' }} onChange={() => {}} {...props} />);
  expect(screen.getByText('first')).toBeInTheDocument();

  await user.click(screen.getByRole('combobox', { name: 'Sample from' }));
  await user.click(screen.getByRole('option', { name: 'Row 2' }));
  expect(screen.getByText('second')).toBeInTheDocument();
});

test('started from an account, it keeps that account', async () => {
  suggestAccount.mockClear();
  const user = userEvent.setup();
  render(<ImportPanel accounts={accounts} initial="b" onDone={() => {}} />);

  await user.upload(screen.getByLabelText('CSV or PDF statement'), new File(['x'], 'jan.csv'));

  expect(screen.getByLabelText('Account')).toHaveValue('b');
  expect(suggestAccount).not.toHaveBeenCalled();
});
