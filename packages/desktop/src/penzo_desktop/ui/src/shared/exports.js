import { createContext, useContext } from 'react';
import { saveFile } from './saveFile.js';

/** Sent on `window` when an export has finished and there is a notification to read. */
export const EXPORT_FINISHED = 'penzo:export-finished';

/**
 * `start(kind, options, fallback)` exports to a file; `fallback` fetches it where the window
 * cannot write it itself. `busy` is true while one is being prepared.
 */
export const ExportContext = createContext({
  busy: false,
  start: async (kind, options, fallback) => saveFile(await fallback()),
});

export const useExports = () => useContext(ExportContext);
