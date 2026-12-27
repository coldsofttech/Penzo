import { Component } from 'react';
import { logCrash } from '../../../logs/logger.js';
import CrashScreen from './CrashScreen.jsx';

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
    return <CrashScreen onReload={() => window.location.reload()} />;
  }
}
