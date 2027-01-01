import { useState } from 'react';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import ProNotice from './ProNotice.jsx';

/**
 * A setting with a Free choice and a Pro one, listed as the Money widget lists its own.
 * `free` and `paid` are `{ label, icon }`; `checked` says the Pro one is chosen.
 */
export default function ProChoice({ label, free, paid, pro, checked, refusal, onChange }) {
  const [refused, setRefused] = useState(false);
  const choose = (value) => {
    const locked = value === 'paid' && !pro;
    setRefused(locked);
    if (!locked) onChange(value === 'paid');
  };
  return (
    <>
      <ListSelect
        label={label}
        value={pro && checked ? 'paid' : 'free'}
        options={[
          { ...free, value: 'free' },
          { ...paid, value: 'paid', pro: !pro },
        ]}
        onChoose={choose}
      />
      {refused && <ProNotice message={refusal} />}
    </>
  );
}
