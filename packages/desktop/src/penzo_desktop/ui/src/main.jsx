import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import 'bootstrap-icons/font/bootstrap-icons.css';
import ExportProvider from './features/exports/ExportProvider.jsx';
import App from './App.jsx';
import ErrorBoundary from './shared/components/ErrorBoundary/ErrorBoundary.jsx';
import './styles/tokens.css';
import './styles/base.css';
import './styles/layout.css';
import './styles/forms.css';
import './styles/pro.css';
import './styles/home.css';
import './styles/home-layout.css';
import './styles/home-cards.css';
import './styles/money-widget.css';
import './styles/reporting.css';
import './styles/greeting.css';
import './styles/picker.css';
import './styles/intro.css';
import './styles/calendar.css';
import './styles/file-picker.css';
import './styles/avatar.css';
import './styles/categories.css';
import './styles/icon-picker.css';
import './styles/crash.css';
import './styles/accordion.css';
import './styles/accounts.css';
import './styles/account-card.css';
import './styles/confirm.css';
import './styles/links.css';
import './styles/accounts-table.css';
import './styles/skeleton.css';
import './styles/tabs.css';
import './styles/settings.css';
import './styles/delete-card.css';
import './styles/panels.css';
import './styles/import.css';
import './styles/segmented.css';
import './styles/transactions.css';
import './styles/transaction-dialog.css';
import './styles/money.css';
import './styles/plans.css';

const root = document.getElementById('root');
if (root) {
  createRoot(root).render(
    <StrictMode>
      <ErrorBoundary>
        <ExportProvider>
          <App />
        </ExportProvider>
      </ErrorBoundary>
    </StrictMode>,
  );
}
