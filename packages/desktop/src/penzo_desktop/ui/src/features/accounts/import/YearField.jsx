import SelectField from '../../../shared/components/SelectField/SelectField.jsx';

const YEARS_BACK = 15;

/** Asks which year a statement ends in, when none of its dates say. */
export default function YearField({ flow }) {
  const latest = new Date().getFullYear();
  const years = Array.from({ length: YEARS_BACK + 1 }, (_, back) => String(latest - back));
  return (
    <>
      <SelectField
        label="Year the statement ends"
        value={flow.year}
        options={[
          { value: '', label: 'Choose a year' },
          ...years.map((each) => ({ value: each, label: each })),
        ]}
        onChange={flow.setYear}
        required
      />
      <p role="status">{flow.yearProblem}</p>
    </>
  );
}
