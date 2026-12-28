import { formatBank, formatFileType, formatType } from '../../shared/statementFormats.js';

export const NO_FORMAT_FILTERS = { search: '', bank: '', type: '', file: '' };

export const filterFormats = (formats, { search, bank, type, file }) => {
  const text = search.trim().toLowerCase();
  return formats.filter(
    (format) =>
      format.name.toLowerCase().includes(text) &&
      (!bank || formatBank(format) === bank) &&
      (!type || formatType(format) === type) &&
      (!file || formatFileType(format) === file),
  );
};

/** The distinct values the saved formats have, as filter options. */
export const filterOptions = (formats, describe) =>
  [...new Set(formats.map(describe))].sort().map((value) => ({ value, label: value }));
