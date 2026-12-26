import { Component } from 'react';
import { logCrash } from '../../../logs/logger.js';

/** Show a way back instead of a blank window when a screen crashes. */
export default class ErrorBoundary extends Component {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error, info) {
    logCrash(error, info.componentStack ?? '');
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <main className="auth">
        <p role="alert">Something went wrong. Close Penzo and open it again.</p>
      </main>
    );
  }
}
