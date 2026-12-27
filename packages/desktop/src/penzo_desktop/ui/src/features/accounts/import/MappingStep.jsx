import { useState } from 'react';
import SegmentedToggle from '../../../shared/components/SegmentedToggle/SegmentedToggle.jsx';
import FieldMap from './FieldMap.jsx';
import FormatPicker from './FormatPicker.jsx';
import FormatSave from './FormatSave.jsx';
import IconButton from './IconButton.jsx';
import ImportCard from './ImportCard.jsx';
import StepActions from './StepActions.jsx';
import {
  cleanMapping,
  defaultName,
  isComplete,
  isSplit,
  matchingFormat,
  sameMapping,
} from './mapping.js';

const MODES = [
  ['single', 'One amount column'],
  ['split', 'Money out and in'],
];

/**
 * Says which column holds what. A saved format matching the headings is preselected, unless
 * `applied`: the rows already read keep the columns they were read with.
 */
export default function MappingStep({ flow, account, institutions, applied, onBack, onNext }) {
  const { staged, formats } = flow;
  const [first] = useState(() => {
    const match = matchingFormat(formats.formats, staged.columns);
    const mapping = (!applied && match?.mapping) || staged.mapping || {};
    return { mapping, id: sameMapping(mapping, match?.mapping) ? match.id : '' };
  });
  const [mapping, setMapping] = useState(first.mapping);
  const [selected, setSelected] = useState(first.id);
  const [split, setSplit] = useState(() => isSplit(first.mapping));
  // What the person has changed about saving; the rest follows the chosen format.
  const [edits, setEdits] = useState({});
  // With saved formats to pick from, the columns start closed.
  const [open, setOpen] = useState(false);
  const chosen = formats.formats.find((each) => each.id === selected);
  const current = cleanMapping(mapping, split);
  const offer = formats.can_save && !sameMapping(current, chosen?.mapping);
  // Saving is suggested for a new mapping, and asked for before a format is changed.
  const target = {
    institution: chosen ? chosen.institution : (account.institution ?? null),
    account_type: chosen ? chosen.account_type : (account.type ?? null),
    ...edits,
  };
  // The suggested name follows the chosen bank and type until one is typed.
  const save = {
    saving: !chosen,
    name: chosen?.editable ? chosen.name : defaultName(account, target, flow.staged.file_type),
    ...target,
  };

  const select = (id) => {
    const format = formats.formats.find((each) => each.id === id);
    setSelected(id);
    setEdits({});
    if (!format) setOpen(true);
    if (format) {
      setMapping(format.mapping);
      setSplit(isSplit(format.mapping));
    }
  };

  return (
    <form
      className="import-form"
      onSubmit={(event) => {
        event.preventDefault();
        const { saving, ...format } = save;
        onNext(current, offer && saving ? format : null);
      }}
    >
      <FormatPicker formats={formats.formats} selected={selected} onSelect={select} />
      <ImportCard
        title="Match your columns"
        help="Choose which column of your file holds what."
        collapsible={formats.formats.length > 0}
        open={open}
        onToggle={setOpen}
        actions={
          <SegmentedToggle
            label="Amounts are in"
            options={MODES}
            value={split ? 'split' : 'single'}
            onChange={(mode) => setSplit(mode === 'split')}
          />
        }
      >
        <FieldMap
          split={split}
          columns={staged.columns}
          sample={staged.sample}
          mapping={mapping}
          onChange={setMapping}
        />
        {!split && (
          <label className="import-switch">
            <span className="import-switch-text">
              <strong>Spending is shown as a positive amount</strong>
              <small>Turn on if your file lists money out without a minus sign.</small>
            </span>
            <input
              type="checkbox"
              role="switch"
              aria-label="Spending is shown as a positive amount"
              checked={Boolean(mapping.invert)}
              onChange={(event) => setMapping({ ...mapping, invert: event.target.checked })}
            />
          </label>
        )}
        {offer && (
          <FormatSave
            account={account}
            institutions={institutions}
            value={save}
            onChange={setEdits}
          />
        )}
      </ImportCard>
      <StepActions>
        <IconButton icon="arrow-left" label="Back" onClick={onBack} />
        <IconButton
          type="submit"
          icon="arrow-right"
          label="Next"
          className="button-primary"
          disabled={flow.busy || !isComplete(current)}
        />
      </StepActions>
    </form>
  );
}
