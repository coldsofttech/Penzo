import { useEffect, useState } from 'react';
import { importOptions } from '../../../api/importers/index.js';

/**
 * The files chosen together, taken one at a time. `results` says what became of each one that is
 * finished with, in order. `several` is whether the plan lets more than one be chosen.
 */
export function useFileQueue() {
  const [several, setSeveral] = useState(null);
  const [files, setFiles] = useState([]);
  const [results, setResults] = useState([]);
  const index = results.length;

  useEffect(() => {
    let gone = false;
    (async () => {
      let answer;
      try {
        answer = await importOptions();
      } catch {
        // One file at a time still works.
      }
      if (!gone) setSeveral(Boolean(answer?.several_files));
    })();
    return () => {
      gone = true;
    };
  }, []);

  return {
    ...{ several, files, results, index },
    // Choosing again replaces the files not yet finished with.
    choose: (chosen) => setFiles([...files.slice(0, index), ...chosen]),
    finish: (result) => setResults([...results, { name: files[index].name, ...result }]),
  };
}
