import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { getExport, startExport } from '../../api/exports/index.js';
import { EXPORT_FINISHED, ExportContext } from '../../shared/exports.js';
import { saveFile } from '../../shared/saveFile.js';
import ExportStatus from './ExportStatus.jsx';

const EVERY = 1000;

/** Runs exports above every page, so moving between pages does not lose them. */
export default function ExportProvider({ children }) {
  // The export being prepared: { id?, file_name }, or null.
  const [job, setJob] = useState(null);
  // Set before the first answer, so a second click cannot open a second dialog.
  const asking = useRef(false);
  const [waiting, setWaiting] = useState(false);
  const busy = waiting || job !== null;

  const start = useCallback(async (kind, options, fallback) => {
    if (asking.current) return;
    asking.current = true;
    setWaiting(true);
    setJob(null);
    try {
      const started = await startExport(kind, options);
      if (!started.available) {
        setJob({ file_name: '' });
        saveFile(await fallback());
        setJob(null);
      } else if (started.id) {
        setJob({ id: started.id, file_name: started.file_name });
      }
    } catch (error) {
      setJob(null);
      throw error;
    } finally {
      asking.current = false;
      setWaiting(false);
    }
  }, []);

  useEffect(() => {
    if (!job?.id) return undefined;
    const timer = setTimeout(async () => {
      try {
        const { state } = await getExport(job.id);
        if (state === 'running') {
          setJob({ ...job });
          return;
        }
        window.dispatchEvent(new Event(EXPORT_FINISHED));
      } catch {
        // Signed out or the app is closing: there is nothing left to wait for.
      }
      setJob(null);
    }, EVERY);
    return () => clearTimeout(timer);
  }, [job]);

  const value = useMemo(() => ({ busy, start }), [busy, start]);

  return (
    <ExportContext value={value}>
      {children}
      <ExportStatus job={job} />
    </ExportContext>
  );
}
