import { useState } from 'react';

/**
 * The password for a locked PDF. `problem` says why one is being asked for, and `details`
 * is what to send with the file.
 */
export function usePdfPassword() {
  const [value, setValue] = useState('');
  const [remember, setRemember] = useState(false);
  const [problem, setProblem] = useState('');

  const reset = () => {
    setValue('');
    setRemember(false);
    setProblem('');
  };

  return {
    ...{ value, setValue, remember, setRemember, problem, setProblem, reset },
    details: value ? { password: value, remember_password: remember } : {},
  };
}
