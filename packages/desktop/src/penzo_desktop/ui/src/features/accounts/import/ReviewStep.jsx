import { useState } from 'react';
import Pager from '../../../shared/components/Pager/Pager.jsx';
import { paginate } from '../../../shared/paginate.js';
import BalanceWarning from './BalanceWarning.jsx';
import IconButton from './IconButton.jsx';
import LayoutNote from './LayoutNote.jsx';
import ReviewRow from './ReviewRow.jsx';
import ReviewToolbar from './ReviewToolbar.jsx';
import { matches } from './review.js';
import { isComplete } from './rows.js';
import SelectAll from './SelectAll.jsx';
import StatementSummary from './StatementSummary.jsx';
import StepActions from './StepActions.jsx';
import { useBalanceCheck } from './useBalanceCheck.js';

/** Every row that was read, for checking before anything is saved. */
export default function ReviewStep({ flow, onBack, onNext }) {
  const { rows, setRows, staged } = flow;
  const [page, setPage] = useState(0);
  const [size, setSize] = useState(25);
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const balance = useBalanceCheck(rows, staged);
  const term = search.trim().toLowerCase();
  const shows = (row) => matches(row, filter) && row.description.toLowerCase().includes(term);
  const listed = rows.filter(shows);
  const view = paginate(listed, { page, size });
  const show = (next, text = search) => {
    setFilter(next);
    setSearch(text);
    setPage(0);
  };
  // Ticking all leaves out what looks already saved; each of those is ticked on its own.
  const tickListed = (include) =>
    setRows(
      rows.map((row) => (shows(row) && !(include && row.duplicate) ? { ...row, include } : row)),
    );
  const chosen = rows.filter((row) => row.include);
  const incomplete = chosen.filter((row) => !isComplete(row, staged.exponent)).length;
  const add = () => {
    const key = Math.max(-1, ...rows.map((row) => row.key)) + 1;
    const blank = { key, date: '', description: '', amount: '', include: true };
    setRows([blank, ...rows]);
    show('all', '');
  };
  return (
    <>
      <LayoutNote staged={staged} formats={flow.formats.formats} onChange={onBack} />
      <StatementSummary staged={staged} rows={rows} />
      <BalanceWarning check={balance} currency={staged} />
      <ReviewToolbar
        {...{ rows, filter, search }}
        onFilter={(next) => show(next)}
        onSearch={(text) => show(filter, text)}
        onAdd={add}
      />
      <table className="accounts-table import-table">
        <thead>
          <tr>
            <th>
              <SelectAll rows={listed.filter((row) => !row.duplicate)} onChange={tickListed} />
            </th>
            {['Date', 'Description', 'Amount', 'Note', ''].map((heading) => (
              <th key={heading}>{heading}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {view.shown.map((row, index) => (
            <ReviewRow
              key={row.key}
              row={row}
              mismatch={balance?.status === 'failed' && row.line === balance.line}
              number={view.start + index + 1}
              exponent={staged.exponent}
              onChange={(next) => setRows(rows.map((each) => (each.key === row.key ? next : each)))}
              onRemove={() => setRows(rows.filter((each) => each.key !== row.key))}
            />
          ))}
        </tbody>
      </table>
      <Pager total={listed.length} view={view} paging={{ size, setPage, setSize }} />
      {incomplete > 0 && <p role="status">{incomplete} chosen row(s) need a date and an amount.</p>}
      <StepActions>
        <IconButton icon="arrow-left" label="Back" onClick={onBack} />
        <IconButton
          icon="arrow-right"
          label="Next"
          className="button-primary"
          disabled={incomplete > 0 || chosen.length === 0}
          onClick={onNext}
        />
      </StepActions>
    </>
  );
}
