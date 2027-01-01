import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import { axe } from 'vitest-axe';
import BalanceWarning from './BalanceWarning.jsx';

const currency = { symbol: '£', exponent: 2, decimal_separator: '.', thousands_separator: ',' };

const show = (check) => render(<BalanceWarning check={check} currency={currency} />);

test('warns with the first line that does not add up', () => {
  show({ status: 'failed', line: 3, difference_minor: -500 });
  expect(screen.getByRole('alert')).toHaveTextContent('at line 3, out by £5.00');
});

test('says what the check does, with a Pro badge, without Pro', async () => {
  const { container } = show({ status: 'locked' });
  expect(screen.getByText('PRO')).toBeInTheDocument();
  expect(screen.getByRole('status')).toHaveTextContent('Checks every row');
  expect(await axe(container)).toHaveNoViolations();
});

test.each([
  ['passed', 'The balances add up.'],
  ['incomplete', 'an amount was not read'],
  ['unavailable', 'no balance to check'],
])('reports a %s check', (status, text) => {
  show({ status });
  expect(screen.getByRole('status')).toHaveTextContent(text);
});

test('shows nothing until the result is known', () => {
  const { container } = show(null);
  expect(container).toBeEmptyDOMElement();
});
