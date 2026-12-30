import { useState } from 'react';
import {
  listFormats,
  readStatement,
  saveFormat,
  saveStatement,
  suggestAccount,
} from '../../../api/importers/index.js';
import { useAction } from '../../../hooks/useAction.js';
import { currenciesOf } from '../../../shared/currencies.js';
import { encodeFile, toReview, toSave } from './rows.js';
import { useJob } from './useJob.js';
import { usePdfPassword } from './usePdfPassword.js';

/**
 * One statement from choosing its file to saving it. `staged` is what was read: without a
 * mapping, the columns still have to be chosen. `summary` is set once it is saved.
 */
export function useImport(accounts, initial) {
  // The account the import was started from, which the file must not change.
  const from = accounts.find((each) => each.id === initial)?.id;
  const [accountId, setAccountId] = useState(from ?? accounts[0]?.id ?? '');
  const [file, setFile] = useState(null);
  // One of the account's currencies, when it holds several; empty for its main one.
  const [picked, setCurrency] = useState('');
  const account = accounts.find((each) => each.id === accountId);
  const currency = account && currenciesOf(account).includes(picked) ? picked : '';
  const [staged, setStaged] = useState(null);
  const [readFrom, setReadFrom] = useState('');
  const pdf = usePdfPassword();
  // The accounts a file covers, when one has to be chosen.
  const [sections, setSections] = useState([]);
  const [section, setSection] = useState('');
  // Asked for when the file's dates have no year.
  const [yearProblem, setYearProblem] = useState('');
  const [year, setYear] = useState('');
  const [rows, setRows] = useState([]);
  const [formats, setFormats] = useState({ can_save: false, formats: [] });
  const [summary, setSummary] = useState(null);
  const action = useAction();
  const { job, track, cancel } = useJob();
  const source = `${accountId}:${currency}:${section}:${year}:${file?.content}`;

  /** Run `task`, saying whether it worked. */
  const attempt = async (task) => {
    let worked = false;
    await action.run(async () => {
      await task();
      worked = true;
    });
    return worked;
  };

  /** Keep the file and, unless already known, preselect the account whose number is in it. */
  const chooseFile = (chosen) =>
    action.run(async () => {
      setFile(null);
      pdf.reset();
      setSections([]);
      setSection('');
      setYearProblem('');
      setYear('');
      if (!chosen) return;
      const content = await encodeFile(chosen);
      setFile({ name: chosen.name, content });
      if (from) return;
      const { account_id: found } = await suggestAccount(content);
      if (accounts.some((each) => each.id === found)) setAccountId(found);
    });

  /**
   * Read the file, with the columns Penzo resolves when there is no `mapping`. Returns what was
   * read, or null when it could not be.
   */
  const read = async (mapping) => {
    let locked = false;
    let choosing = false;
    let undated = false;
    let answer;
    const worked = await attempt(async () => {
      const details = {
        account_id: accountId,
        currency: currency || undefined,
        file_name: file.name,
        content: file.content,
        mapping,
        section: section || undefined,
        year: year ? Number(year) : undefined,
        ...pdf.details,
      };
      answer = await track('Reading the file', (options) => readStatement(details, options));
      locked = Boolean(answer.password_problem);
      pdf.setProblem(answer.password_problem ?? '');
      if (locked) return;
      choosing = Boolean(answer.sections?.length);
      if (choosing) {
        setSections(answer.sections);
        return;
      }
      undated = Boolean(answer.year_problem);
      setYearProblem(answer.year_problem ?? '');
      if (undated) return;
      if (!mapping) setFormats(await listFormats(accountId));
      setStaged(answer);
      setReadFrom(source);
      setRows(toReview(answer.rows, answer.exponent));
    });
    return worked && !locked && !choosing && !undated ? answer : null;
  };

  const keepFormat = (format, mapping) =>
    attempt(async () => {
      const { columns, file_type } = staged;
      await saveFormat({ ...format, account_id: accountId, mapping, columns, file_type });
      setFormats(await listFormats(accountId));
    });

  const save = ({ skipDuplicates = false } = {}) =>
    attempt(async () => {
      const kept = skipDuplicates
        ? rows.map((row) => (row.duplicate ? { ...row, include: false } : row))
        : rows;
      const details = {
        account_id: accountId,
        currency: staged.currency,
        file_name: staged.file_name,
        file_sha256: staged.file_sha256,
        // Sent again so that Penzo can keep an encrypted copy.
        content: file.content,
        rows: toSave(kept, staged.exponent),
        invert: Boolean(staged.mapping?.invert),
      };
      setSummary(await track('Importing', (options) => saveStatement(details, options)));
    });

  return {
    ...{ currency, setCurrency },
    ...{ accountId, setAccountId, file, chooseFile, read, staged, pdf },
    // Whether the chosen account and file are not the ones `staged` came from.
    stale: !staged || source !== readFrom,
    ...{ formats, keepFormat, job, cancel },
    ...{ sections, section, setSection },
    ...{ yearProblem, year, setYear },
    ...{
      rows,
      setRows,
      save,
      summary,
      busy: action.busy,
      error: action.error,
      clearError: action.clear,
    },
  };
}
