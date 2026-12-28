import { createContext } from 'react';

/**
 * How a plan limit leads to Pro: `{ admin, open }`. It is null before sign-in, where
 * there is no page to open.
 */
export const UpgradeContext = createContext(null);
