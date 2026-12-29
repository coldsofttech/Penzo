import { createContext } from 'react';

const nothing = () => {};

/** What widgets share: notifications, links to the app's pages and the family's main currency. */
export const HomeContext = createContext({
  notices: [],
  onRead: nothing,
  onOpen: nothing,
  mainCurrency: '',
});
