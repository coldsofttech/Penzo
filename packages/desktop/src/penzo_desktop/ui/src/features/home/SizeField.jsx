import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import { SIZES } from './sizes.js';

/** Which size a widget is, each one with a picture of its shape. */
export default function SizeField({ value, onChange }) {
  return <ListSelect label="Size" value={value} options={SIZES} onChoose={onChange} />;
}
