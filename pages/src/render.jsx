import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.js';
import Layout from './Layout.jsx';

/** Show one page of the site inside the shared header and footer. */
export function render(content) {
  createRoot(document.getElementById('root')).render(
    <StrictMode>
      <Layout>{content}</Layout>
    </StrictMode>,
  );
}
