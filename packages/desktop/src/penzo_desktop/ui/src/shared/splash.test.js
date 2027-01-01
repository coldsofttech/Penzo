import { describe, expect, it } from 'vitest';
import { hideSplash } from './splash.js';

describe('hideSplash', () => {
  it('removes the start-up screen, and does nothing once it has gone', () => {
    document.body.innerHTML = '<div id="splash"></div>';
    hideSplash();
    expect(document.getElementById('splash')).toBeNull();
    expect(() => hideSplash()).not.toThrow();
  });
});
