import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import BalanceWarning from './BalanceWarning.jsx';

const currency = { symbol: '£', exponent: 2, decimal_separator: '.', thousands_separator: ',' };

const show = (check) => render(<BalanceWarning check={check} currency={currency} />);

test('warns with the first line that does not add up', () => {
  show({ status: 'failed', line: 3, difference_minor: -500 });
  expect(screen.getByRole('alert')).toHaveTextContent('at line 3, out by £5.00');
});

test('shows only a Pro badge without Pro', () => {
  show({ status: 'locked' });
  expect(screen.getByText('PRO')).toBeInTheDocument();
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();
});

test.each([null, { status: 'passed' }, { status: 'not_checked' }])(
  'says nothing for %o',
  (check) => {
    const { container } = show(check);
    expect(container).toBeEmptyDOMElement();
  },
);
