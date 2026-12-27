import { createContext } from 'react';

/** Whether account details may be read on screen. Hidden unless someone asks to see them. */
export const RevealContext = createContext(false);
