import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test } from 'vitest';
import { mockApi } from '../../test/mockApi.js';
import DiagnosticsSettings from './DiagnosticsSettings.jsx';

test('runs and shows the report', async () => {
  mockApi({ 'GET /api/v1/diagnostics': { text: 'Penzo: 0.1.0' } });
  render(<DiagnosticsSettings />);

  await userEvent.click(screen.getByRole('button', { name: 'Run diagnostics' }));

  expect(await screen.findByText('Penzo: 0.1.0')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Save as file' })).toBeInTheDocument();
});
