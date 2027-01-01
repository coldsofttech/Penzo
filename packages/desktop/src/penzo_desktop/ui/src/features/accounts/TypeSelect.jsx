import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import { ACCOUNT_TYPES, TYPE_ICONS } from './types.js';

/** Picks the account type, showing each type's icon. A type with no room is marked as Pro. */
export default function TypeSelect({ value, isFree, onChoose }) {
  const options = ACCOUNT_TYPES.map((option) => ({
    ...option,
    icon: TYPE_ICONS.get(option.value),
    pro: !isFree(option.value),
  }));
  return <ListSelect label="Type" value={value} options={options} onChoose={onChoose} />;
}
