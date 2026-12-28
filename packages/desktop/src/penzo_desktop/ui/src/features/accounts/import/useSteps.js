import { useState } from 'react';
import { sameMapping } from './mapping.js';
import { toReview } from './rows.js';

/**
 * Which step the import is on: 0 file, 1 columns, 2 review, 3 import. It moves forward one step
 * at a time. `pending` is what waits for the person to agree to lose their edits.
 */
export function useSteps(flow, onDone) {
  const [step, setStep] = useState(0);
  const [applied, setApplied] = useState(false);
  const [pending, setPending] = useState(null);
  const { staged, rows } = flow;

  const edited = () =>
    Boolean(staged) &&
    JSON.stringify(rows) !== JSON.stringify(toReview(staged.rows, staged.exponent));
  const unlessEdited = (action) => (edited() ? setPending(() => action) : action());

  // A saved format was confirmed when it was saved, so its rows go straight to review.
  const showRead = ({ layout }) => {
    const saved = layout === 'saved';
    setApplied(saved);
    setStep(saved ? 2 : 1);
  };

  const readFile = () => {
    if (!flow.stale) return setStep(staged.layout === 'saved' ? 2 : 1);
    return unlessEdited(async () => {
      const read = await flow.read();
      if (read) showRead(read);
    });
  };

  const applyColumns = (mapping, format) => {
    const finish = async () => {
      if (format && !(await flow.keepFormat(format, mapping))) return;
      setApplied(true);
      setStep(2);
    };
    // The same columns give the same rows, so any edits to them are kept.
    if (sameMapping(mapping, staged.mapping)) return finish();
    return unlessEdited(async () => {
      if (await flow.read(mapping)) await finish();
    });
  };

  return {
    current: flow.summary ? 3 : step,
    applied,
    goTo: setStep,
    readFile,
    applyColumns,
    cancel: () => unlessEdited(onDone),
    pending,
    dismiss: () => setPending(null),
    confirm: () => {
      setPending(null);
      pending();
    },
  };
}
