import { useAction } from '../hooks/useAction.js';
import { useExports } from './exports.js';

/**
 * The "Export data first" button of a dialog that deletes. While `busy` is true the export is
 * still being written, so nothing should be deleted yet.
 *
 * @param {'family' | 'profile'} kind
 * @param {(format: string) => Promise<object>} fetchFile
 */
export function useExportOffer(kind, fetchFile) {
  const exports = useExports();
  const { run, error, busy } = useAction();
  const waiting = busy || exports.busy;
  const start = () => {
    if (waiting) return;
    run(() => exports.start(kind, { file_format: 'csv' }, () => fetchFile('csv')));
  };
  return { busy: waiting, error, extra: { label: 'Export data first', onClick: start } };
}
