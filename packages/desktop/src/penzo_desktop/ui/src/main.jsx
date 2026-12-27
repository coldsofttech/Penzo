import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import 'bootstrap-icons/font/bootstrap-icons.css';
import App from './App.jsx';
import ErrorBoundary from './shared/components/ErrorBoundary/ErrorBoundary.jsx';
import './styles/tokens.css';
import './styles/base.css';
import './styles/layout.css';
import './styles/forms.css';
import './styles/pro.css';
import './styles/picker.css';
import './styles/intro.css';
import './styles/calendar.css';
import './styles/avatar.css';
import './styles/categories.css';
import './styles/crash.css';
import './styles/accounts.css';
import './styles/confirm.css';
import './styles/accounts-table.css';
import './styles/skeleton.css';

const root = document.getElementById('root');
if (root) {
  createRoot(root).render(
    <StrictMode>
      <ErrorBoundary>
        <App />
      </ErrorBoundary>
    </StrictMode>,
  );
}
