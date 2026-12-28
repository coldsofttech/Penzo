import { createContext } from 'react';

const nothing = () => {};

/** The app's notifications and its pages, for what the home page links to. */
export const HomeContext = createContext({ notices: [], onRead: nothing, onOpen: nothing });
